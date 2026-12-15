import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, batch_generate
from mlx_lm.sample_utils import make_sampler

# --- CONFIGURATION ---
MODEL_ID = "mlx-community/gpt-oss-20b-OptiQ-4bit"

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "years_standard_test.json"
OUTPUT_FILE = SCRIPT_DIR / "years_standard_gpt_oss_20b_4bit_1024.jsonl"

BATCH_SIZE = 16     # Reduced from 32 to avoid KV cache memory pressure at 1024 max tokens
MAX_TOKENS = 1024   # Full reasoning headroom for Harmony analysis + final answer
REASONING_EFFORT = "medium"  # "low", "medium", or "high"
# ---------------------

def extract_answer(text: str) -> str:
    # Strip Harmony reasoning/analysis blocks so internal thoughts don't trigger false matches
    if "<|channel|>final<|message|>" in text:
        text = text.split("<|channel|>final<|message|>")[-1]
    elif "<|end|>" in text:
        text = text.split("<|end|>")[-1]

    match = re.search(r"\b(True|False)\b", text, re.IGNORECASE)
    return match.group(1).capitalize() if match else "Unknown"

def main():
    print(f"Loading model: {MODEL_ID}...", flush=True)
    model, tokenizer = load(MODEL_ID)

    # Greedy decoding (temp=0.0) for 100% deterministic evaluation
    sampler = make_sampler(temp=0.0)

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
                messages = [
                    {
                        "role": "developer",
                        "content": "Respond with only 'True' or 'False'. Do not explain."
                    },
                    {
                        "role": "user",
                        "content": ex["input"]
                    }
                ]
                try:
                    ids = tokenizer.apply_chat_template(
                        messages,
                        tokenize=True,
                        add_generation_prompt=True,
                        reasoning_effort=REASONING_EFFORT,
                    )
                except TypeError:
                    # Fallback if tokenizer template doesn't expose reasoning_effort kwarg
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
                f"| Unknown: {unknown} | Elapsed: {elapsed:.0f}s",
                flush=True,
            )

    print(f"\nFinished! Final Accuracy: {correct}/{total} ({correct / total:.2%})")
    print(f"Results saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
