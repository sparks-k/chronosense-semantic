import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, batch_generate
from mlx_lm.sample_utils import make_sampler

# --- CONFIGURATION ---
# Match BATCH_SIZE to your model's tier on 24GB M4 Pro:
#   Tier 1 (~2.2 GB, 4B):        BATCH_SIZE = 32
#   Tier 2 (~8.3-9.2 GB, 14B):   BATCH_SIZE = 16
#   Tier 3 (~12-15.3 GB, MoE):   BATCH_SIZE = 8  (gpt-oss-20b can use 16)
#   Tier 3/4 (~16.5-19.6 GB):    BATCH_SIZE = 4  (GLM-4-32B: 2; run `sudo sysctl iogpu.wired_limit_mb=21504` for >18GB)
# sudo sysctl iogpu.wired_limit_mb=20480

MODEL_ID = "mlx-community/GLM-4.7-Flash-4bit"
BATCH_SIZE = 1
MAX_TOKENS = 1024
REASONING_EFFORT = "low"  # "low" prevents Qwen 3.8 / gpt-oss from overthinking factual dates

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "possibility_abstract_test.json"

safe_model_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", MODEL_ID.split("/")[-1])
OUTPUT_FILE = SCRIPT_DIR / f"possibility_abstract_{safe_model_name}_1024.jsonl"
# ---------------------

INSTRUCTION = "Think concisely, then respond with only 'Yes' or 'No'." # Change for possibility!!!!


def get_sampler_for_model(model_id: str):
    """Uses reasoning-safe sampling for thinking models and greedy decoding for non-thinking."""
    if "glm-4-32b" in model_id.lower():
        return make_sampler(temp=0.0)
    mx.random.seed(42)
    return make_sampler(temp=0.6, top_p=0.95, top_k=20)


def build_prompt_ids(tokenizer, user_input: str, model_id: str, reasoning_effort: str = "low"):
    """Builds tokenized prompt with proper role layout and reasoning kwargs."""
    mid = model_id.lower()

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


def extract_answer(text: str) -> str:
    """Safely extracts True/False only from the post-reasoning final answer block."""
    # 1. OpenAI Harmony format (gpt-oss-20b)
    if "<|channel|>final<|message|>" in text:
        target = text.split("<|channel|>final<|message|>")[-1]
        target = re.split(r"<\|return\|>|<\|end\|>", target)[0]
    elif "<|channel|>analysis" in text:
        return "Unknown"

    # 2. Gemma 4 format (<|channel>thought ... <channel|>)
    elif "<channel|>" in text:
        target = text.split("<channel|>")[-1]
    elif "<|channel>thought" in text:
        return "Unknown"

    # 3. XML </think> format (handles both <think>...</think> AND prompt-injected <think>)
    elif "</think>" in text:
        target = text.split("</think>")[-1]
    elif "<think>" in text:
        return "Unknown"

    # 4. Non-thinking / direct output (e.g., GLM-4-32B)
    else:
        target = text

    matches = re.findall(r"\b(Yes|No)\b", target, re.IGNORECASE) # change for possibility !!!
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
