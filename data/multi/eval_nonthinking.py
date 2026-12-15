import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, batch_generate
from mlx_lm.sample_utils import make_sampler

# --- CONFIGURATION ---
# Recommended BATCH_SIZE per tier on 24GB M4 Pro (MAX_TOKENS = 16):
#   Tier 1 (~4.5-4.6 GB, 8B):          BATCH_SIZE = 32
#   Tier 2 (~7.5-8.4 GB, 12B-14B):     BATCH_SIZE = 16
#   Tier 3/4 (~13.3-16.5 GB, 24B-27B): BATCH_SIZE = 8  (use 4-6 for 27B dense)

MODEL_ID = "mlx-community/gemma-3-text-27b-it-4bit"
BATCH_SIZE = 8
MAX_TOKENS = 16

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "possibility_abstract_test.json"

# Auto-generate a clean output filename per model
safe_model_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", MODEL_ID.split("/")[-1])
OUTPUT_FILE = SCRIPT_DIR / f"possibility_abstract_{safe_model_name}_16.jsonl"
# ---------------------

INSTRUCTION = "Respond with only 'Yes' or 'No'. Do not explain." # CHANGE FOR POSSIBILITY 


def build_nonthinking_prompt_ids(tokenizer, user_input: str, model_id: str):
    """Builds a tokenized prompt that forces immediate output (no thinking tokens)."""
    mid = model_id.lower()

    # Gemma 3 / Gemma 4 / Mistral work best with instruction folded into the user turn
    if any(tag in mid for tag in ("gemma", "mistral", "ministral")):
        messages = [
            {"role": "user", "content": f"{INSTRUCTION}\n\n{user_input}"}
        ]
    else:
        messages = [
            {"role": "system", "content": INSTRUCTION},
            {"role": "user", "content": user_input},
        ]

    # 1. Try native chat template with enable_thinking=False if supported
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

    # 2. Force-close thinking tags if the template left thinking open on older mlx-lm/transformers
    if "gemma-4" in mid and "<|channel>thought" not in prompt_str:
        prompt_str += "<|channel>thought\n<channel|>"
    elif any(tag in mid for tag in ("qwen3", "qwen-3")) and "<think>" not in prompt_str:
        prompt_str += "<think>\n\n</think>\n\n"

    return tokenizer.encode(prompt_str, add_special_tokens=False)


def extract_answer(text: str) -> str:
    # Strip any stray empty thinking wrappers if echoed back
    if "<channel|>" in text:
        text = text.split("<channel|>")[-1]
    if "</think>" in text:
        text = text.split("</think>")[-1]

    match = re.search(r"\b(Yes|No)\b", text, re.IGNORECASE) # CHANGE FOR POSSIBILITY 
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
