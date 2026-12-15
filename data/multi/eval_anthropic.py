import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from anthropic import Anthropic

# --- CONFIGURATION ---
# Current Claude 4.5 / 4.6 model IDs (or use "claude-sonnet-4-6", "claude-opus-4-6", "claude-haiku-4-5-20251001"):
MODEL_ID = "claude-sonnet-4-6"

ENABLE_THINKING = False   # False -> direct MAX_TOKENS = 16 | True -> extended thinking (MAX_TOKENS = 1024+)
MAX_TOKENS = 16           # Use 16 when ENABLE_THINKING=False; use >= 2048 when ENABLE_THINKING=True (budget_tokens=1024)
THINKING_BUDGET = 1024    # Only used when ENABLE_THINKING=True (must be >= 1024 and < MAX_TOKENS)
CONCURRENCY = 8           # Parallel API requests (keep at 5-10 to avoid rate limits)

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "years_standard_test.json"

mode_tag = f"thinking_{THINKING_BUDGET}" if ENABLE_THINKING else f"{MAX_TOKENS}"
safe_model_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", MODEL_ID)
OUTPUT_FILE = SCRIPT_DIR / f"years_standard_{safe_model_name}_{mode_tag}.jsonl"
# ---------------------

INSTRUCTION = "Respond with only 'True' or 'False'. Do not explain."


def extract_answer(text: str) -> str:
    matches = re.findall(r"\b(True|False)\b", text, re.IGNORECASE)
    return matches[-1].capitalize() if matches else "Unknown"


def evaluate_single(client: Anthropic, orig_idx: int, ex: dict) -> dict:
    """Sends one question to the Anthropic Messages API with basic retry handling."""
    ground_truth = max(ex["target_scores"], key=ex["target_scores"].get)

    kwargs = {
        "model": MODEL_ID,
        "system": INSTRUCTION,
        "messages": [{"role": "user", "content": ex["input"]}],
    }

    if ENABLE_THINKING:
        # Extended thinking requires max_tokens > budget_tokens and temperature=1.0 (default)
        kwargs["max_tokens"] = max(MAX_TOKENS, THINKING_BUDGET + 64)
        kwargs["thinking"] = {"type": "enabled", "budget_tokens": THINKING_BUDGET}
    else:
        kwargs["max_tokens"] = MAX_TOKENS
        kwargs["temperature"] = 0.0

    for attempt in range(4):
        try:
            response = client.messages.create(**kwargs)

            # Separate thinking blocks from the visible text block
            thinking_parts = []
            text_parts = []
            for block in response.content:
                if block.type == "thinking":
                    thinking_parts.append(block.thinking)
                elif block.type == "text":
                    text_parts.append(block.text)

            final_text = "\n".join(text_parts).strip()
            pred = extract_answer(final_text)

            # Wrap thinking in <think>...</think> so summarize_results.py counts ThinkTok automatically
            if thinking_parts:
                raw_output = f"<think>\n{''.join(thinking_parts)}\n</think>\n{final_text}"
            else:
                raw_output = final_text

            return {
                "id": orig_idx,
                "prediction": pred,
                "ground_truth": ground_truth,
                "correct": (pred == ground_truth),
                "raw_output": raw_output,
            }

        except Exception as e:
            if attempt == 3:
                return {
                    "id": orig_idx,
                    "prediction": "Unknown",
                    "ground_truth": ground_truth,
                    "correct": False,
                    "raw_output": f"API_ERROR: {e}",
                }
            time.sleep(2 ** attempt)


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError("ANTHROPIC_API_KEY environment variable is not set.")

    client = Anthropic()

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        examples = json.load(f)["examples"]

    # Check if resuming a partially completed run
    completed_ids = set()
    correct = 0
    unknown = 0
    if OUTPUT_FILE.exists():
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    completed_ids.add(rec["id"])
                    if rec["correct"]:
                        correct += 1
                    if rec["prediction"] == "Unknown":
                        unknown += 1
        print(f"Resuming: {len(completed_ids)}/{len(examples)} already done.", flush=True)

    pending = [(idx, ex) for idx, ex in enumerate(examples) if idx not in completed_ids]
    total = len(examples)
    start_time = time.time()

    print(
        f"Running {MODEL_ID} (thinking={ENABLE_THINKING}, concurrency={CONCURRENCY}) "
        f"on {len(pending)} remaining questions...",
        flush=True,
    )

    with open(OUTPUT_FILE, "a", encoding="utf-8") as out_f:
        for i in range(0, len(pending), CONCURRENCY):
            batch = pending[i : i + CONCURRENCY]

            with ThreadPoolExecutor(max_workers=CONCURRENCY) as pool:
                futures = [
                    pool.submit(evaluate_single, client, orig_idx, ex)
                    for orig_idx, ex in batch
                ]
                batch_records = [fut.result() for fut in as_completed(futures)]

            # Keep output ordered by ID within each chunk
            batch_records.sort(key=lambda r: r["id"])

            for rec in batch_records:
                if rec["correct"]:
                    correct += 1
                if rec["prediction"] == "Unknown":
                    unknown += 1
                out_f.write(json.dumps(rec, ensure_ascii=False) + "\n")

            out_f.flush()
            done = len(completed_ids) + min(i + CONCURRENCY, len(pending))
            elapsed = time.time() - start_time
            print(
                f"[{done}/{total}] Accuracy: {correct / done:.1%} "
                f"| Unknown: {unknown} | Elapsed: {elapsed:.0f}s",
                flush=True,
            )

    print(f"\nFinished! Final Accuracy: {correct}/{total} ({correct / total:.2%})")
    print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
