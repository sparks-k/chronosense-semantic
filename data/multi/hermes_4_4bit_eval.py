import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, batch_generate
from mlx_lm.sample_utils import make_sampler

# This is the thinking model

# --- CONFIGURATION ---
# ~8.3 GB download — leaves ~15 GB free on your 24GB M4 Pro
MODEL_ID = "mlx-community/Hermes-4-14B-4bit"

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "prompts.json"  # Update filename if yours is named differently
OUTPUT_FILE = SCRIPT_DIR / "results_hermes4_14b_thinking_1024.jsonl"

BATCH_SIZE = 8      # Safe & fast for a 14B reasoning model on 24GB unified memory
MAX_TOKENS = 1024   # Gives plenty of room for <think>...</think> reasoning to finish
# ---------------------

def extract_answer(text: str) -> str:
    # Strip out the <think>...</think> block so we only match the final answer
    clean_text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    # If </think> never closed before hitting MAX_TOKENS, mark as truncated
    if "<think>" in clean_text and "</think>" not in text:
        return "Unknown"
    match = re.search(r"\b(True|False)\b", clean_text, re.IGNORECASE)
    return match.group(1).capitalize() if match else "Unknown"

def main():
    print(f"Loading model: {MODEL_ID}...", flush=True)
    model, tokenizer = load(MODEL_ID)

    # Nous Research's recommended sampling parameters for Hermes 4 reasoning mode
    sampler = make_sampler(temp=0.6, top_p=0.95)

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

    with open(OUTPUT_FILE, "a", encoding="utf-8") as out_f:
        for i in range(0, len(pending), BATCH_SIZE):
            batch_items = pending[i : i + BATCH_SIZE]
            batch_ids = []

            for _, ex in batch_items:
                # Hermes 4 triggers <think>...</think> when given explicit thinking instructions
                messages = [
                    {
                        "role": "system",
                        "content": (
                            "You are a deep thinking AI, you may use extremely long chains of thought to deeply "
                            "consider the problem and deliberate with yourself via systematic reasoning processes "
                            "to help come to a correct solution prior to answering. You should enclose your thoughts "
                            "and internal monologue inside <think> </think> tags, and then provide your solution "
                            "or response to the problem ending with only 'True' or 'False'."
                        ),
                    },
                    {"role": "user", "content": ex["input"]},
                ]
                ids = tokenizer.apply_chat_template(
                    messages,
                    tokenize=True,
                    add_generation_prompt=True,
                )
                batch_ids.append(ids)

            result = batch_generate(
                model,
                tokenizer,
                prompts=batch_ids,
                max_tokens=MAX_TOKENS,
                sampler=sampler,
                verbose=False,
            )

            mx.clear_cache()

            for (orig_idx, ex), raw_output in zip(batch_items, result.texts):
                pred = extract_answer(raw_output)
                ground_truth = max(ex["target_scores"], key=ex["target_scores"].get)
                is_correct = (pred == ground_truth)

                if is_correct:
                    correct += 1
                if pred == "Unknown":
                    unknown += 1

                record = {
                    "id": orig_idx,
                    "prediction": pred,
                    "ground_truth": ground_truth,
                    "correct": is_correct,
                    "raw_output": raw_output.strip(),
                }
                out_f.write(json.dumps(record, ensure_ascii=False) + "\n")

            out_f.flush()
            done = len(completed_ids) + min(i + BATCH_SIZE, len(pending))
            elapsed = time.time() - start_time
            print(
                f"[{done}/{total}] Accuracy: {correct / done:.1%} "
                f"| Truncated (Unknown): {unknown} | Elapsed: {elapsed:.0f}s",
                flush=True,
            )

    print(f"\nFinished! Final Accuracy: {correct}/{total} ({correct / total:.2%})")
    print(f"Total Truncated (Unknown): {unknown}/{total}")
    print(f"Results saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
