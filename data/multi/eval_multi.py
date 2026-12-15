import json
import re
from mlx_lm import load, batch_generate

# 1. Config
MODEL_ID = "mlx-community/Qwen2.5-7B-Instruct-4bit"
INPUT_FILE = "necessity_abstract_test.json"
OUTPUT_FILE = "results.jsonl"
BATCH_SIZE = 32  # Short prompts + short outputs easily fit at batch size 32 on 24GB
MAX_TOKENS = 16  # Only needs to output "True" or "False"

model, tokenizer = load(MODEL_ID)

# 2. Load BIG-bench JSON
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

examples = data["examples"]

# 3. Tokenize inputs with a system instruction to enforce clean True/False answers
tokenized_prompts = []
for ex in examples:
    messages = [
        {"role": "system", "content": "Respond with only 'True' or 'False'. Do not explain."},
        {"role": "user", "content": ex["input"]}
    ]
    ids = tokenizer.apply_chat_template(
        messages, tokenize=True, add_generation_prompt=True
    )
    tokenized_prompts.append(ids)

def extract_answer(text: str) -> str:
    match = re.search(r"\b(True|False)\b", text, re.IGNORECASE)
    return match.group(1).capitalize() if match else "Unknown"

# 4. Run batches, score accuracy, and save to JSONL
correct = 0
total = len(examples)

with open(OUTPUT_FILE, "w", encoding="utf-8") as out_f:
    for i in range(0, total, BATCH_SIZE):
        batch_ids = tokenized_prompts[i : i + BATCH_SIZE]
        batch_ex = examples[i : i + BATCH_SIZE]

        result = batch_generate(
            model,
            tokenizer,
            prompts=batch_ids,
            max_tokens=MAX_TOKENS,
            verbose=False,
        )

        for idx, (ex, raw_output) in enumerate(zip(batch_ex, result.texts)):
            pred = extract_answer(raw_output)
            # Find which label has score == 1
            ground_truth = max(ex["target_scores"], key=ex["target_scores"].get)
            is_correct = (pred == ground_truth)
            if is_correct:
                correct += 1

            record = {
                "id": i + idx,
                "input": ex["input"],
                "raw_output": raw_output.strip(),
                "prediction": pred,
                "ground_truth": ground_truth,
                "correct": is_correct,
            }
            out_f.write(json.dumps(record, ensure_ascii=False) + "\n")

        print(f"Processed {min(i + BATCH_SIZE, total)}/{total} | Running Accuracy: {correct / min(i + BATCH_SIZE, total):.1%}")

print(f"\nFinal Accuracy: {correct}/{total} ({correct / total:.2%})")
