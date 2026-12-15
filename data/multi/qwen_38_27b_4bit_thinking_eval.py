import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, generate
from mlx_lm.sample_utils import make_sampler

# --- CONFIGURATION ---
MODEL_ID = "lukaskremla/Qwen3.8-27B-4bit-MLX-TextOnly"

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "years_standard_test.json"  # Update filename if yours is named differently
OUTPUT_FILE = SCRIPT_DIR / "years_standard_qwen38_27b_thinking_1024.jsonl"

MAX_TOKENS = 1024
# ---------------------

def extract_answer(text: str) -> str:
    # Remove the <think>...</think> block so we only match the final answer
    clean_text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    # If </think> never closed before hitting MAX_TOKENS, treat as truncated/Unknown
    if "<think>" in clean_text:
        return "Unknown"
    match = re.search(r"\b(True|False)\b", clean_text, re.IGNORECASE)
    return match.group(1).capitalize() if match else "Unknown"

def main():
    print(f"Loading model: {MODEL_ID}...")
    model, tokenizer = load(MODEL_ID)

    # Recommended Qwen3.8 thinking sampler settings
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
        print(f"Resuming: {len(completed_ids)}/{len(examples)} already done.")

    total = len(examples)
    start_time = time.time()

    with open(OUTPUT_FILE, "a", encoding="utf-8") as out_f:
        for idx, ex in enumerate(examples):
            if idx in completed_ids:
                continue

            # Zero-shot prompt lets Qwen3.8 use its built-in <think> reasoning freely
            messages = [
                {
                    "role": "system",
                    "content": "Think carefully step by step about the timeline of events, then end with only 'True' or 'False'."
                },
                {"role": "user", "content": ex["input"]},
            ]

            prompt_str = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=True,
            )

            raw_output = generate(
                model,
                tokenizer,
                prompt=prompt_str,
                max_tokens=MAX_TOKENS,
                sampler=sampler,
                kv_bits=4,
                verbose=False,
            )

            # Free Metal cache immediately after every prompt
            mx.clear_cache()

            pred = extract_answer(raw_output)
            ground_truth = max(ex["target_scores"], key=ex["target_scores"].get)
            is_correct = (pred == ground_truth)

            if is_correct:
                correct += 1
            if pred == "Unknown":
                unknown += 1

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
                print(
                    f"[{done}/{total}] Accuracy: {correct / done:.1%} "
                    f"| Truncated (Unknown): {unknown} | Elapsed: {elapsed:.0f}s"
                )

    print(f"\nFinished! Final Accuracy: {correct}/{total} ({correct / total:.2%})")
    print(f"Total Truncated (Unknown): {unknown}/{total}")
    print(f"Results saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
