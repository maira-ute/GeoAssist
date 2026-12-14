
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent

DATASET_PATH = ROOT / "answer_quality_questions.json"
ORIGINAL_PATH = ROOT / "questions.json"


def normalize(text):
    return " ".join(text.lower().split()).rstrip("?.")


def main():
    with open(DATASET_PATH, encoding="utf-8") as file:
        questions = json.load(file)

    with open(ORIGINAL_PATH, encoding="utf-8") as file:
        original_questions = json.load(file)

    if len(questions) != 20:
        raise ValueError("Expected exactly 20 questions")

    ids = [item["id"] for item in questions]

    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate question IDs detected")

    question_texts = [
        normalize(item["question"]) for item in questions
    ]

    if len(set(question_texts)) != len(question_texts):
        raise ValueError("Duplicate questions detected")

    original_texts = {
        normalize(item["question"])
        for item in original_questions
    }

    duplicates = set(question_texts) & original_texts

    if duplicates:
        raise ValueError(
            f"Questions duplicate the original dataset: {duplicates}"
        )

    subsets = Counter()
    categories = Counter()
    total_elements = 0

    for item in questions:
        question_id = item["id"]
        subset = item["subset"]
        elements = item["expected_elements"]

        if subset not in ["development", "held_out"]:
            raise ValueError(f"Invalid subset: {question_id}")

        if not item["question"].strip():
            raise ValueError(f"Empty question: {question_id}")

        if len(elements) != 4:
            raise ValueError(
                f"{question_id}: expected four answer elements"
            )

        if any(
            not isinstance(element, str) or not element.strip()
            for element in elements
        ):
            raise ValueError(f"Invalid answer element: {question_id}")

        if len({normalize(e) for e in elements}) != 4:
            raise ValueError(f"Duplicate elements: {question_id}")

        subsets[subset] += 1
        categories[item["category"]] += 1
        total_elements += len(elements)

    if subsets["development"] != 8:
        raise ValueError("Expected 8 development questions")

    if subsets["held_out"] != 12:
        raise ValueError("Expected 12 held-out questions")

    print("=" * 60)
    print("GEOASSIST - ANSWER QUALITY DATASET VALIDATION")
    print("=" * 60)

    print(f"\nTotal questions: {len(questions)}")
    print(f"Unique question IDs: {len(set(ids))}")
    print(f"Expected answer elements: {total_elements}")
    print(f"Exact duplicates from original dataset: {len(duplicates)}")

    print("\nDATASET SPLIT")

    for subset, count in sorted(subsets.items()):
        print(f"{subset}: {count} questions")

    print("\nQUESTION CATEGORIES")

    for category, count in sorted(categories.items()):
        print(f"{category}: {count}")

    print("\nAll structural validation checks passed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
