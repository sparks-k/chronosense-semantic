import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, batch_generate
from mlx_lm.sample_utils import make_sampler

MODEL_ID = "[ENTER MODEL ID HERE]" # Change for your target model's HF URL
BATCH_SIZE = 8 # Change according to memory constraints of your system
MAX_TOKENS = 16 # Keep this constant to replicate our experiments

ROOT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = ROOT_DIR / "data/single/after/task_test.json" # Default - change dir for whatever test file you want to evaluate on

# Auto-generates a file in the evaluation directory according to model ID, makes sure filename is safe for system
safe_model_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", MODEL_ID.split("/")[-1])
OUTPUT_FILE = Path(__file__).resolve().parent / f"years_after_standard_{safe_model_name}_16.jsonl" # Change according to tested [category_relation_setting]

# For instruct models, a single-pass
INSTRUCTION = "Respond with only 'True' or 'False'. Do not explain." # For necessity/years tasks only; 'Yes/'No' for possibility

def build_nonthinking_prompt_ids(tokenizer, user_input: str, model_id: str):
    mid = model_id.lower()

    # Gemma 3/Gemma 4 and Mistral/Ministral models work best with instruction folded into the user content
    if any(tag in mid for tag in ("gemma", "mistral", "ministral")):
        messages = [
            {"role": "user", "content": f"{INSTRUCTION}\n\n{user_input}"}
        ]
    else:
        messages = [
            {"role": "system", "content": INSTRUCTION},
            {"role": "user", "content": user_input},
        ]

    # Try native chat template with enable_thinking=False (checks if supported by native)
    try:
        prompt_str = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
    except TypeError:
        prompt_str = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )

    # Forcibly remove thinking tags if the template left them on
    if "gemma-4" in mid and "<|channel>thought" not in prompt_str:
        prompt_str += "<|channel>thought\n<channel|>"
    elif any(tag in mid for tag in ("qwen3", "qwen-3")) and "<think>" not in prompt_str:
        prompt_str += "<think>\n\n</think>\n\n"

    return tokenizer.encode(prompt_str, add_special_tokens=False)


def extract_answer(text: str) -> str:
    # Checks for and strips empty thinking wrappers
    if "<channel|>" in text:
        text = text.split("<channel|>")[-1]
    if "</think>" in text:
        text = text.split("</think>")[-1]

    match = re.search(r"\b(True|False)\b", text, re.IGNORECASE) # Again, change to Yes/No for possibility tasks
    return match.group(1).capitalize() if match else "Unknown"


def main():
    print(f"Loading model: {MODEL_ID}...", flush=True)
    model, tokenizer = load(MODEL_ID)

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
            batch_ids = [
                build_nonthinking_prompt_ids(tokenizer, ex["input"], MODEL_ID)
                for _, ex in batch_items
            ]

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

                # Collects invalid outputs as unknowns (these function as incorrect predictions)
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
                # Writes results to live JSON file
                out_f.write(json.dumps(record, ensure_ascii=False) + "\n")

            out_f.flush()
            done = len(completed_ids) + min(i + BATCH_SIZE, len(pending))
            elapsed = time.time() - start_time
            # Prints time elapsed during run and live accuracy score (per batch) to console
            print(
                f"[{done}/{total}] Accuracy: {correct / done:.1%} "
                f"| Unknown: {unknown} | Elapsed: {elapsed:.0f}s",
                flush=True,
            )

    # Calculates and prints an accuracy score when run finishes to console 
    print(f"\nFinished! Final Accuracy: {correct}/{total} ({correct / total:.2%})")
    print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
