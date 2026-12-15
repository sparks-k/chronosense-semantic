import json
import re
import time
from pathlib import Path
import mlx.core as mx
from mlx_vlm import load, generate

# --- CONFIGURATION ---
MODEL_ID = "lazzyfair/Qwen4-35B-A3B-COTW-MLX-24GB"
MAX_TOKENS = 2048  # Increased from 1024 to prevent mid-thought truncation on Qwen4
REASONING_EFFORT = "low"
RETRY_UNKNOWN = True  # Re-runs previous "Unknown" predictions when resuming

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "years_standard_test.json"

safe_model_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", MODEL_ID.split("/")[-1])
OUTPUT_FILE = SCRIPT_DIR / f"years_standard_{safe_model_name}_{MAX_TOKENS}.jsonl"
# ---------------------

INSTRUCTION = "Think concisely, then respond with only 'True' or 'False'."


def get_sampling_kwargs(model_id: str) -> dict:
    """Uses reasoning-safe sampling for thinking models and greedy decoding for non-thinking."""
    if "glm-4-32b" in model_id.lower():
        return {"temperature": 0.0}
    mx.random.seed(42)
    return {"temperature": 0.6, "top_p": 0.95, "top_k": 20}


def clear_mlx_cache() -> None:
    """Clears MLX GPU memory safely across different MLX versions."""
    if hasattr(mx, "clear_cache"):
        mx.clear_cache()
    elif hasattr(mx, "metal") and hasattr(mx.metal, "clear_cache"):
        mx.metal.clear_cache()


def build_prompt_text(processor, user_input: str, model_id: str, reasoning_effort: str = "low") -> str:
    """Builds formatted prompt string with proper role layout and reasoning kwargs."""
    tokenizer = getattr(processor, "tokenizer", processor)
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
                tokenize=False,
                add_generation_prompt=True,
                **kwargs,
            )
        except Exception:
            continue

    raise RuntimeError("Failed to apply chat template for the loaded tokenizer.")


def extract_answer(text: str) -> str:
    """Safely extracts True/False only from the post-reasoning final answer block."""
    if "<|channel|>final<|message|>" in text:
        target = text.split("<|channel|>final<|message|>")[-1]
        target = re.split(r"<\|return\|>|<\|end\|>", target)[0]
    elif "<|channel|>analysis" in text:
        return "Unknown"
    elif "<channel|>" in text:
        target = text.split("<channel|>")[-1]
    elif "<|channel>thought" in text:
        return "Unknown"
    elif "</think>" in text:
        target = text.split("</think>")[-1]
    elif "<think>" in text:
        return "Unknown"
    else:
        target = text

    matches = re.findall(r"\b(True|False)\b", target, re.IGNORECASE)
    return matches[-1].capitalize() if matches else "Unknown"


def main():
    print(f"Loading model: {MODEL_ID}...", flush=True)
    model, processor = load(MODEL_ID)
    sampling_kwargs = get_sampling_kwargs(MODEL_ID)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        examples = json.load(f)["examples"]

    valid_records = {}
    if OUTPUT_FILE.exists():
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    if RETRY_UNKNOWN and rec["prediction"] == "Unknown":
                        continue
                    valid_records[rec["id"]] = rec

        # Rewrite file cleanly without stale "Unknown" entries if retrying
        if RETRY_UNKNOWN:
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                for rec in valid_records.values():
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")

        print(f"Resuming: {len(valid_records)}/{len(examples)} already done.", flush=True)

    completed_ids = set(valid_records.keys())
    correct = sum(1 for r in valid_records.values() if r["correct"])
    unknown = sum(1 for r in valid_records.values() if r["prediction"] == "Unknown")

    pending = [(idx, ex) for idx, ex in enumerate(examples) if idx not in completed_ids]
    total = len(examples)
    start_time = time.time()

    with open(OUTPUT_FILE, "a", encoding="utf-8") as out_f:
        for i, (orig_idx, ex) in enumerate(pending, start=1):
            prompt_text = build_prompt_text(processor, ex["input"], MODEL_ID, REASONING_EFFORT)

            result = generate(
                model,
                processor,
                prompt=prompt_text,
                max_tokens=MAX_TOKENS,
                verbose=False,
                **sampling_kwargs,
            )
            raw_output = result.text if hasattr(result, "text") else str(result)

            clear_mlx_cache()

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

            done = len(completed_ids) + i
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
