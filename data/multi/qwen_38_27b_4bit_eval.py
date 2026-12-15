# Run single-batch Qwen 3.8 27B
import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, generate

# --- CONFIGURATION ---
# 12.7GB 3-bit model (fits safely in 24GB RAM without sudo sysctl changes)
# Swap to "mlx-community/Qwen3.8-27B-OptiQ-4bit" ONLY if you run `sudo sysctl iogpu.wired_limit_mb=20480` first

#MODEL_ID = "leonsarmiento/Qwen3.8-27B-3bit-mlx"
MODEL_ID = "lukaskremla/Qwen3.8-27B-4bit-MLX-TextOnly"
SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "possibility_abstract_test.json"
OUTPUT_FILE = SCRIPT_DIR / "poss_abstract_qwen38_27b.jsonl"

#SCRIPT_DIR = Path(__file__).resolve().parent
#INPUT_FILE = SCRIPT_DIR / "prompts.json"          # Update filename if yours is named differently
#OUTPUT_FILE = SCRIPT_DIR / "results_qwen38_27b.jsonl"

USE_THINKING = False                              # False = fast (~2-4 mins); True = slow (~20+ mins)
MAX_TOKENS = 1024 if USE_THINKING else 16 # Go up incrementally in experiments, max 1024 on a M4 Pro
# ---------------------

def extract_answer(text: str) -> str:
    clean_text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    match = re.search(r"\b(Yes|No)\b", clean_text, re.IGNORECASE) # Change for possibility
    return match.group(1).capitalize() if match else "Unknown"

def main():
    print(f"Loading model: {MODEL_ID}...")
    model, tokenizer = load(MODEL_ID)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        examples = json.load(f)["examples"]

    # Check if we are resuming a partially completed run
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
        print(f"Resuming from existing file: {len(completed_ids)}/{len(examples)} already done.")

    total = len(examples)
    start_time = time.time()

    with open(OUTPUT_FILE, "a", encoding="utf-8") as out_f:
        for idx, ex in enumerate(examples):
            if idx in completed_ids:
                continue

            messages = [
                {"role": "system", "content": "Respond with only 'Yes' or 'No'."}, # Change for possibility
                {"role": "user", "content": ex["input"]},
            ]

            prompt_str = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=USE_THINKING,
            )

            raw_output = generate(
                model,
                tokenizer,
                prompt=prompt_str,
                max_tokens=MAX_TOKENS,
                verbose=False,
            )

            # Free Metal cache immediately after every prompt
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
            if done % 10 == 0 or done == total:
                elapsed = time.time() - start_time
                print(f"[{done}/{total}] Accuracy: {correct / done:.1%} | Elapsed: {elapsed:.0f}s")

    print(f"\nFinished! Final Accuracy: {correct}/{total} ({correct / total:.2%})")
    print(f"Results saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
