import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, batch_generate
from mlx_lm.sample_utils import make_sampler

MODEL_ID = "[ENTER MODEL ID HERE]" # Change for your target model's HF URL
BATCH_SIZE = 1 # Change according to memory constraints of your system
MAX_TOKENS = 1024 # Keep this constant to replicate our experiments
REASONING_EFFORT = "low"  # "low" prevents Qwen 3.8 / gpt-oss from overthinking factual dates

ROOT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = ROOT_DIR / "data/single/after/task_test.json" # Default - change dir for whatever test file you want to evaluate on

# Auto-generates a file in the evaluation directory according to model ID, makes sure filename is safe for system
safe_model_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", MODEL_ID.split("/")[-1])
OUTPUT_FILE = Path(__file__).resolve().parent / f"years_after_standard_{safe_model_name}_1024.jsonl" # Change according to tested [category_relation_setting]
# ---------------------

INSTRUCTION = "Think concisely, then respond with only 'True' or 'False'." # For necessity/years tasks only; 'Yes/'No' for possibility

def get_sampler_for_model(model_id: str):
    mx.random.seed(42)
    return make_sampler(temp=0.6, top_p=0.95, top_k=20) # Settings for our experiments; can be changed for your own evaluation

def build_prompt_ids(tokenizer, user_input: str, model_id: str, reasoning_effort: str = "low"):
    mid = model_id.lower()
    # Specific templates for models we tested that don't handle reasoning tags well
    if "gpt-oss" in mid:
        messages = [
            {"role": "developer", "content": INSTRUCTION},
            {"role": "user", "content": user_input},
        ]
    elif "gemma" in mid:
        messages = [
            {"role": "user", "content": f"{INSTRUCTION}\n\n{user_input}"},
        ]
    else:
        messages = [
            {"role": "system", "content": INSTRUCTION},
            {"role": "user", "content": user_input},
        ]

    # Makes sure reasoning/thinking is on for models that support more than one mode
    kwarg_options = (
        {"enable_thinking": True, "reasoning_effort": reasoning_effort},
        {"enable_thinking": True},
        {"reasoning_effort": reasoning_effort},
        {},
    )

    for kwargs in kwarg_options:
        try:
            return tokenizer.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True,
                **kwargs,
            )
        except Exception:
            continue

    raise RuntimeError("Failed to apply chat template for the loaded tokenizer.")

# Extracts 'True/False' from the output
def extract_answer(text: str) -> str:
    # OpenAI Harmony format (gpt-oss-20b)
    if "<|channel|>final<|message|>" in text:
        target = text.split("<|channel|>final<|message|>")[-1]
        target = re.split(r"<\|return\|>|<\|end\|>", target)[0]
    elif "<|channel|>analysis" in text:
        return "Unknown"

    # Gemma 4 format (<|channel>thought ... <channel|>)
    elif "<channel|>" in text:
        target = text.split("<channel|>")[-1]
    elif "<|channel>thought" in text:
        return "Unknown"

    # XML </think> format
    elif "</think>" in text:
        target = text.split("</think>")[-1]
    elif "<think>" in text:
        return "Unknown"

    # Non-thinking / direct output (not applicable in our experiments, but included for completeness)
    else:
        target = text

    matches = re.findall(r"\b(True|False)\b", target, re.IGNORECASE) # Again, change to Yes/No for possibility tasks
    return matches[-1].capitalize() if matches else "Unknown"

def main():
    print(f"Loading model: {MODEL_ID}...", flush=True)
    model, tokenizer = load(MODEL_ID)
    sampler = get_sampler_for_model(MODEL_ID)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        examples = json.load(f)["examples"]

    completed_ids = set()
    correct = 0
    unknown = 0
     # Check if resuming a partially completed run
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
                build_prompt_ids(tokenizer, ex["input"], MODEL_ID, REASONING_EFFORT)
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

                if is_correct:
                    correct += 1
                if pred == "Unknown": # Collects invalid outputs as unknowns (these function as incorrect predictions)
                    unknown += 1

                record = {
                    "id": orig_idx,
                    "prediction": pred,
                    "ground_truth": ground_truth,
                    "correct": is_correct,
                    "raw_output": raw_output.strip(),
                }
                out_f.write(json.dumps(record, ensure_ascii=False) + "\n") # Writes results to live JSON file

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
