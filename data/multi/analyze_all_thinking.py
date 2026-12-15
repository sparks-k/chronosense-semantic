import csv
import json
import re
from collections import defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "years_standard_test.json"
SUMMARY_CSV = SCRIPT_DIR / "benchmark_summary.csv"
HARDEST_CSV = SCRIPT_DIR / "hardest_questions.csv"


def split_thinking_chars(raw: str) -> tuple[int, int]:
    """Splits character count into (thinking_chars, final_answer_chars)."""
    if "<|channel|>final<|message|>" in raw:
        parts = raw.split("<|channel|>final<|message|>", 1)
        return len(parts[0]), len(parts[1])
    if "<|channel|>analysis" in raw:
        return len(raw), 0
    if "<|channel>thought" in raw:
        if "<channel|>" in raw:
            parts = raw.split("<channel|>", 1)
            return len(parts[0]), len(parts[1])
        return len(raw), 0
    if "<think>" in raw:
        if "</think>" in raw:
            parts = raw.split("</think>", 1)
            return len(parts[0]), len(parts[1])
        return len(raw), 0
    return 0, len(raw)


def main():
    files = sorted(SCRIPT_DIR.glob("years_standard_*.jsonl"))
    if not files:
        print(f"No 'years_standard_*.jsonl' files found in {SCRIPT_DIR}")
        return

    # Load original questions if available for question-level error analysis
    questions_by_id = {}
    if INPUT_FILE.exists():
        with open(INPUT_FILE, "r", encoding="utf-8") as f:
            for idx, ex in enumerate(json.load(f).get("examples", [])):
                questions_by_id[idx] = ex.get("input", "")

    rows = []
    # Track per-question outcomes across all models: q_id -> {model_name: (pred, correct, ground_truth)}
    question_tracker = defaultdict(dict)
    ground_truths = {}

    for path in files:
        model_name = path.stem.replace("years_standard_", "")
        total = 0
        correct = 0
        unknown = 0
        think_toks = 0
        ans_toks = 0

        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                qid = rec["id"]
                pred = rec.get("prediction", "Unknown")
                is_corr = bool(rec.get("correct"))
                gt = rec.get("ground_truth", "")
                raw = rec.get("raw_output", "")

                total += 1
                if is_corr:
                    correct += 1
                if pred == "Unknown":
                    unknown += 1

                t_chars, a_chars = split_thinking_chars(raw)
                think_toks += (t_chars // 4)
                ans_toks += max(1, a_chars // 4) if a_chars else 0

                question_tracker[qid][model_name] = (pred, is_corr)
                if gt:
                    ground_truths[qid] = gt

        valid = total - unknown
        acc = (correct / total * 100) if total else 0.0
        valid_acc = (correct / valid * 100) if valid else 0.0
        unknown_pct = (unknown / total * 100) if total else 0.0

        rows.append({
            "Model": model_name,
            "Completed": total,
            "Correct": correct,
            "Accuracy (%)": round(acc, 2),
            "Valid-Only Acc (%)": round(valid_acc, 2),
            "Unknown": unknown,
            "Unknown (%)": round(unknown_pct, 2),
            "Avg Think Tok": round(think_toks / total, 1) if total else 0.0,
            "Avg Total Tok": round((think_toks + ans_toks) / total, 1) if total else 0.0,
        })

    rows.sort(key=lambda r: (r["Accuracy (%)"], r["Valid-Only Acc (%)"]), reverse=True)

    # 1. Print Summary Leaderboard
    header = (
        f"{'Model':<42} | {'Done':>4} | {'Acc':>6} | {'ValidAcc':>8} | "
        f"{'Unk':>3} | {'ThinkTok':>8} | {'TotTok':>6}"
    )
    print(header)
    print("-" * len(header))
    for r in rows:
        print(
            f"{r['Model'][:42]:<42} | "
            f"{r['Completed']:>4} | "
            f"{r['Accuracy (%)']:>5.1f}% | "
            f"{r['Valid-Only Acc (%)']:>7.1f}% | "
            f"{r['Unknown']:>3} | "
            f"{r['Avg Think Tok']:>8.1f} | "
            f"{r['Avg Total Tok']:>6.1f}"
        )

    with open(SUMMARY_CSV, "w", newline="", encoding="utf-8") as csv_f:
        writer = csv.DictWriter(csv_f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # 2. Question-Level Disagreement & Universal Misses
    model_names = [r["Model"] for r in rows]
    hardest_rows = []
    for qid, outcomes in question_tracker.items():
        num_tested = len(outcomes)
        num_correct = sum(1 for _, corr in outcomes.values() if corr)
        pass_rate = (num_correct / num_tested * 100) if num_tested else 0.0

        row = {
            "ID": qid,
            "Pass Rate (%)": round(pass_rate, 1),
            "Models Correct": f"{num_correct}/{num_tested}",
            "Ground Truth": ground_truths.get(qid, ""),
            "Question": questions_by_id.get(qid, ""),
        }
        for m in model_names:
            row[m] = outcomes[m][0] if m in outcomes else "-"
        hardest_rows.append(row)

    # Sort from 0% pass rate (all models failed) upward
    hardest_rows.sort(key=lambda r: (r["Pass Rate (%)"], r["ID"]))

    if hardest_rows:
        with open(HARDEST_CSV, "w", newline="", encoding="utf-8") as csv_f:
            writer = csv.DictWriter(csv_f, fieldnames=list(hardest_rows[0].keys()))
            writer.writeheader()
            writer.writerows(hardest_rows)

        zero_pass = [r for r in hardest_rows if r["Pass Rate (%)"] == 0.0]
        print(f"\nUniversal misses (0% pass rate across all models): {len(zero_pass)} questions")
        for r in zero_pass[:5]:
            preview = (r["Question"][:85] + "...") if len(r["Question"]) > 85 else r["Question"]
            print(f"  - [ID {r['ID']}] GT={r['Ground Truth']} | {preview}")

    print(f"\nSaved model leaderboard to: {SUMMARY_CSV}")
    print(f"Saved question-by-question breakdown to: {HARDEST_CSV}")


if __name__ == "__main__":
    main()

# Overall Acc (Correct / Total): Penalizes models that run out of their 1,024-token thinking budget (Unknown) or fail to follow formatting rules.
# Valid Acc (Correct / Non-Unknown): Shows how accurate a model is when it actually finishes thinking—helping you spot whether a model needs MAX_TOKENS = 2048 instead of 1024.
# True/False Split: Immediately flags if a smaller model is blindly guessing "True" (or "False") on almost every question.