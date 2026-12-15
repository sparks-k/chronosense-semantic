#  Run 16 token on ministral

import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, generate
from mlx_lm.sample_utils import make_sampler

# --- CONFIGURATION ---
# ~4.6 GB download — leaves ~19 GB free on your 24GB M4 Pro
MODEL_ID = "mlx-community/Mistral-Small-3.2-24B-Instruct-2506-4bit"

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "possibility_abstract_test.json"
OUTPUT_FILE = SCRIPT_DIR / "possibility_abstract_Mistral-Small-3.2-24B-Instruct-2506-4bit.jsonl"
BATCH_SIZE = 8
MAX_TOKENS = 16
# ---------------------

def extract_answer(text: str) -> str:
    match = re.search(r"\b(Yes|No)\b", text, re.IGNORECASE) # remember to change only for possibility
    return match.group(1).capitalize() if match else "Unknown"

def main():
    print(f"Loading model: {MODEL_ID}...", flush=True)
    model, tokenizer = load(MODEL_ID, tokenizer_config={"fix_mistral_regex": True},) # Make sure this is on

    # Greedy decoding (temp=0.0) for deterministic True/False evaluation
    sampler = make_sampler(temp=0.0)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        examples = json.load(f)["examples"]

    completed_ids = set()
    correct = 0
    if OUTPUT_FILE.exists():
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    completed_ids.add(rec["id"])
                    if rec["correct"]:
                        correct += 1
        print(f"Resuming: {len(completed_ids)}/{len(examples)} already done.", flush=True)

    total = len(examples)
    start_time = time.time()

    with open(OUTPUT_FILE, "a", encoding="utf-8") as out_f:
        for idx, ex in enumerate(examples):
            if idx in completed_ids:
                continue

            # Fold instruction directly into user turn for universal Mistral compatibility
            messages = [
                {
                    "role": "user",
                    "content": f"Respond with only 'Yes' or 'No'. Do not explain.\n\n{ex['input']}"
                }
            ]

            prompt_str = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
            )

            raw_output = generate(
                model,
                tokenizer,
                prompt=prompt_str,
                max_tokens=MAX_TOKENS,
                sampler=sampler,
                verbose=False,
            )

            mx.clear_cache()

            pred = extract_answer(raw_output)
            ground_truth = max(ex["target_scores"], key=ex["target_scores"].get)
            is_correct = (pred == ground_truth)
            if is_correct:
                correct += 1

            record = {
                "id": idx,
                "prediction": pred,
                "ground_truth": ground_truth,
                "correct": is_correct,
                "raw_output": raw_output.strip(),
            }
            out_f.write(json.dumps(record, ensure_ascii=False) + "\n")
            out_f.flush()

            done = idx + 1
            if done % 25 == 0 or done == total:
                elapsed = time.time() - start_time
                print(
                    f"[{done}/{total}] Accuracy: {correct / done:.1%} | Elapsed: {elapsed:.0f}s",
                    flush=True,
                )

    print(f"\nFinished! Final Accuracy: {correct}/{total} ({correct / total:.2%})")
    print(f"Results saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
