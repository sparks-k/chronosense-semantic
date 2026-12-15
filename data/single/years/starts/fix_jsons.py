# Translate back into a dict, remove the unwanted entries, turn back into json with better formatting
import json
from pathlib import Path

base_dir = Path(__file__).resolve().parent.parent
abstract_test = json.load(open(f'{base_dir}/starts/abstract_task_test.json'))
standard_test = json.load(open(f'{base_dir}/starts/task_test.json'))
abstract_train = json.load(open(f'{base_dir}/starts/abstract_task_train.json'))
standard_train = json.load(open(f'{base_dir}/starts/task_train.json'))

def main():
    with open("abstract_task_test.json", "w", encoding="utf-8") as f:
        json.dump(abstract_test, f, indent=4, ensure_ascii=False)
    with open("task_test.json", "w", encoding="utf-8") as f:
        json.dump(standard_test, f, indent=4, ensure_ascii=False)
    with open("abstract_task_train.json", "w", encoding="utf-8") as f:
        json.dump(abstract_train, f, indent=4, ensure_ascii=False)
    with open("task_train.json", "w", encoding="utf-8") as f:
        json.dump(standard_train, f, indent=4, ensure_ascii=False)

main()