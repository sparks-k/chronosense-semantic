import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, batch_generate
from mlx_lm.sample_utils import make_sampler

# --- CONFIGURATION ---
# Swap MODEL_ID from your 11-model list and match BATCH_SIZE to its tier:
#   Tier 1 (~2.2 GB, 4B):        BATCH_SIZE = 32
#   Tier 2 (~8.3-9.2 GB, 14B):   BATCH_SIZE = 16
#   Tier 3 (~12-15.3 GB, MoE):   BATCH_SIZE = 8  (gpt-oss-20b can use 16)
#   Tier 3/4 (~16.5-19.6 GB):    BATCH_SIZE = 4  (GLM-4-32B: 2; run `sudo sysctl iogpu.wired_limit_mb=21504` for >18GB)

MODEL_ID = "mlx-community/gemma-4-26b-a4b-it-4bit"
BATCH_SIZE = 8
MAX_TOKENS = 1024
REASONING_EFFORT = "medium"  # Used by gpt-oss-20b and Qwen 3.8 ("low", "medium", "high")

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "years_standard_test.json"

# Auto-generate a clean output filename per model
safe_model_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", MODEL_ID.split("/")[-1])
OUTPUT_FILE = SCRIPT_DIR / f"years_standard_{safe_model_name}_1024.jsonl"
# ---------------------

INSTRUCTION = "Respond with only 'True' or 'False'. Do not explain."

ALT_INSTRUCTION = "Think step by step, then end your final response with only 'True' or 'False'."


def build_prompt_ids(tokenizer, user_input: str, reasoning_effort: str = "medium"):
    """Builds tokenized prompt with automatic system-role and reasoning-kwarg fallback."""
    sys_user_messages = [
        {"role": "system", "content": INSTRUCTION},
        {"role": "user", "content": user_input},
    ]
    folded_user_messages = [
        {"role": "user", "content": f"{INSTRUCTION}\n\n{user_input}"},
    ]

    kwarg_options = (
        {"enable_thinking": True, "reasoning_effort": reasoning_effort},
        {"enable_thinking": True},
        {"reasoning_effort": reasoning_effort},
        {},
    )

    for messages in (sys_user_messages, folded_user_messages):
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
        # Cut off inside Harmony analysis block before reaching the final channel
        return "Unknown"

    # 2. Gemma 4 format (<|channel>thought ... <channel|>)
    elif "<|channel>thought" in text:
        if "<channel|>" in text:
            target = text.split("<channel|>")[-1]
        else:
            return "Unknown"

    # 3. Standard XML <think>...</think> (Qwen 3/3.6/3.8, DeepSeek-R1, Phi-4, Hermes 4, Nemotron)
    elif "<think>" in text:
        if "</think>" in text:
            target = text.split("</think>")[-1]
        else:
            return "Unknown"

    # 4. Non-thinking / direct output (e.g., GLM-4-32B)
    else:
        target = text

    match = re.search(r"\b(True|False)\b", target, re.IGNORECASE)
    return match.group(1).capitalize() if match else "Unknown"


def main():
    print(f"Loading model: {MODEL_ID}...", flush=True)
    model, tokenizer = load(MODEL_ID)

    # Greedy decoding (temp=0.0) for deterministic evaluation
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
                build_prompt_ids(tokenizer, ex["input"], REASONING_EFFORT)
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
