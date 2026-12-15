import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from openai import OpenAI

# --- CONFIGURATION ---
# Current OpenAI API models (e.g., "gpt-6.2-astra", "gpt-6.2-sol", "gpt-6.1-terra", "gpt-6-luna", or "gpt-5-mini"):
MODEL_ID = "gpt-6.2-sol"

ENABLE_THINKING = False     # False -> reasoning={"effort": "none"} (MAX_TOKENS = 16) | True -> reasoning enabled (MAX_TOKENS = 1024)
MAX_TOKENS = 16             # Use 16 when ENABLE_THINKING=False; use 1024 when ENABLE_THINKING=True
REASONING_EFFORT = "low"    # Used when ENABLE_THINKING=True ("minimal", "low", "medium", "high", "xhigh")
CONCURRENCY = 10            # Parallel API requests

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "years_standard_test.json"

mode_tag = f"reasoning_{REASONING_EFFORT}_{MAX_TOKENS}" if ENABLE_THINKING else f"{MAX_TOKENS}"
safe_model_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", MODEL_ID)
OUTPUT_FILE = SCRIPT_DIR / f"years_standard_{safe_model_name}_{mode_tag}.jsonl"
# ---------------------

INSTRUCTION = "Respond with only 'True' or 'False'. Do not explain."


def extract_answer(text: str) -> str:
    matches = re.findall(r"\b(True|False)\b", text, re.IGNORECASE)
    return matches[-1].capitalize() if matches else "Unknown"


def evaluate_single(client: OpenAI, orig_idx: int, ex: dict) -> dict:
    """Sends one question to OpenAI's Responses API with retry handling."""
    ground_truth = max(ex["target_scores"], key=ex["target_scores"].get)

    kwargs = {
        "model": MODEL_ID,
        "instructions": INSTRUCTION,
        "input": ex["input"],
        "max_output_tokens": max(16, MAX_TOKENS),  # OpenAI Responses API minimum is 16
    }

    if ENABLE_THINKING:
        kwargs["reasoning"] = {"effort": REASONING_EFFORT}
    else:
        # Disable reasoning tokens on GPT-5.x / GPT-6.x models for direct 16-token output
        kwargs["reasoning"] = {"effort": "none"}
        kwargs["temperature"] = 0.0

    for attempt in range(4):
        try:
            response = client.responses.create(**kwargs)

            final_text = (response.output_text or "").strip()
            pred = extract_answer(final_text)

            # OpenAI hides raw chain-of-thought text, but reports exact reasoning_tokens in usage
            reasoning_tokens = 0
            if getattr(response, "usage", None) and getattr(response.usage, "output_tokens_details", None):
                reasoning_tokens = response.usage.output_tokens_details.reasoning_tokens or 0

            # Pad <think> block proportionally (4 chars/tok) so summarize_results.py logs exact ThinkTok
            if reasoning_tokens > 0:
                raw_output = f"<think>{'x' * (reasoning_tokens * 4)}</think>\n{final_text}"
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
            # Fallback if testing an older non-reasoning model (e.g., gpt-4.1) that rejects reasoning={"effort": "none"}
            if "reasoning" in str(e).lower() and "reasoning" in kwargs:
                kwargs.pop("reasoning", None)
                continue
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
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY environment variable is not set.")

    client = OpenAI()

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
