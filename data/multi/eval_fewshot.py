# Same but with few shot examples

import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, generate

# --- CONFIGURATION ---
MODEL_ID = "lukaskremla/Qwen3.8-27B-4bit-MLX-TextOnly"

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "prompts.json"
OUTPUT_FILE = SCRIPT_DIR / "results_qwen38_27b_fewshot.jsonl"

USE_THINKING = False
MAX_TOKENS = 1024 if USE_THINKING else 16

# 3-shot examples covering distinct temporal interval logic patterns
FEW_SHOT_MESSAGES = [
    {"role": "system", "content": "Respond with only 'True' or 'False'."},
    # Shot 1: False (overlap vs. simultaneous end)
    {
        "role": "user",
        "content": "The event 'X' and the event 'Y' have identical beginning and ending times. The event 'Z' began during the event 'Y' and ended after it had finished. Does 'X' start earlier than 'Z' and conclude at the same time? Answer True or False."
    },
    {"role": "assistant", "content": "False"},
    # Shot 2: True (containment / during)
    {
        "role": "user",
        "content": "The event 'P' started after the event 'Q' began and ended before the event 'Q' finished. The event 'R' has the exact same start and end times as 'Q'. Does 'P' happen entirely within the duration of 'R'? Answer True or False."
    },
    {"role": "assistant", "content": "True"},
    # Shot 3: False (transitivity / meets)
    {
        "role": "user",
        "content": "The event 'M' ended at the exact moment the event 'N' began. The event 'O' started before 'M' ended and finished during 'N'. Did 'O' start after 'N' began? Answer True or False."
    },
    {"role": "assistant", "content": "False"},
]
# ---------------------

def extract_answer(text: str) -> str:
    clean_text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    match = re.search(r"\b(True|False)\b", clean_text, re.IGNORECASE)
    return match.group(1).capitalize() if match else "Unknown"

def main():
    print(f"Loading model: {MODEL_ID}...")
    model, tokenizer = load(MODEL_ID)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        examples = json.load(f)["examples"]

    # Check if resuming a partially completed run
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
        print(f"Resuming: {len(completed_ids)}/{len(examples)} already done.")

    total = len(examples)
    start_time = time.time()

    with open(OUTPUT_FILE, "a", encoding="utf-8") as out_f:
        for idx, ex in enumerate(examples):
            if idx in completed_ids:
                continue

            # Combine the few-shot conversation history with the actual test prompt
            messages = FEW_SHOT_MESSAGES + [
                {"role": "user", "content": ex["input"]}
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

if __name__ == "__main__":
    main()
