import json
import re
import mlx.core as mx
from mlx_lm import load, batch_generate, generate
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

# Use a 4-bit text-only MLX build to save ~1.5GB of vision-tower RAM
MODEL_ID = "lukaskremla/Qwen3.8-27B-4bit-MLX-TextOnly"
INPUT_FILE = SCRIPT_DIR / "necessity_abstract_test.json"
OUTPUT_FILE = SCRIPT_DIR / "necc_abstract_qwen38_27b.jsonl"

# Keep batch size conservative (4-8) so total memory stays under ~20GB
BATCH_SIZE = 1

# Set to True for high-accuracy temporal reasoning (slower), False for instant True/False
USE_THINKING = False 
MAX_TOKENS = 2048 if USE_THINKING else 16

model, tokenizer = load(MODEL_ID)

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    examples = json.load(f)["examples"]

tokenized_prompts = []
for ex in examples:
    messages = [
        {"role": "system", "content": "Respond with only 'True' or 'False'."},
        {"role": "user", "content": ex["input"]}
    ]
    ids = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        enable_thinking=USE_THINKING,  # Controls Qwen3.8's built-in reasoning mode
    )
    tokenized_prompts.append(ids)

def extract_answer(text: str) -> str:
    # Strip out any <think>...</think> block if thinking is enabled
    clean_text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    match = re.search(r"\b(True|False)\b", clean_text, re.IGNORECASE)
    return match.group(1).capitalize() if match else "Unknown"

correct = 0
total = len(examples)

with open(OUTPUT_FILE, "w", encoding="utf-8") as out_f:
    for i in range(0, total, BATCH_SIZE):
        batch_ids = tokenized_prompts[i : i + BATCH_SIZE]
        batch_ex = examples[i : i + BATCH_SIZE]

        # Changed from batch_generate to generate for batch_size = 1
        result = batch_generate(
            model,
            tokenizer,
            prompts=batch_ids,
            max_tokens=MAX_TOKENS,
            verbose=False,
        )
        mx.clear_cache()

        for idx, (ex, raw_output) in enumerate(zip(batch_ex, result.texts)):
            pred = extract_answer(raw_output)
            ground_truth = max(ex["target_scores"], key=ex["target_scores"].get)
            is_correct = (pred == ground_truth)
            if is_correct:
                correct += 1

            out_f.write(json.dumps({
                "id": i + idx,
                "prediction": pred,
                "ground_truth": ground_truth,
                "correct": is_correct,
                "raw_output": raw_output.strip(),
            }, ensure_ascii=False) + "\n")

        print(f"Processed {min(i + BATCH_SIZE, total)}/{total} | Accuracy: {correct / min(i + BATCH_SIZE, total):.1%}")

print(f"\nFinal Accuracy: {correct}/{total} ({correct / total:.2%})")
