
import json
from pathlib import Path
from collections import Counter


EVALUATION_FOLDER = Path(__file__).resolve().parent

DATASET_PATH = (
    EVALUATION_FOLDER / "enrichment_questions.json"
)

PREVIOUS_DATASETS = [
    "questions.json",
    "answer_quality_questions.json"
]

EXPECTED_CATEGORIES = {
    "gis_fundamentals": 5,
    "qgis": 5,
    "arcgis_geoprocessing": 5,
    "geodatabase_data_quality": 5,
    "arcpy_automation": 5,
    "arcgis_enterprise": 5
}


def normalize(text):
    return " ".join(text.lower().split()).rstrip("?.")


print("=" * 65)
print("ENRICHMENT DATASET VALIDATION")
print("=" * 65)

questions = json.loads(
    DATASET_PATH.read_text(encoding="utf-8-sig")
)

if not isinstance(questions, list):
    raise ValueError("Dataset must contain a list")

if len(questions) != 30:
    raise ValueError(
        f"Expected 30 questions, found {len(questions)}"
    )

ids = set()
question_texts = set()

for item in questions:

    for field in ["id", "category", "question"]:

        if (
            not isinstance(item.get(field), str)
            or not item[field].strip()
        ):
            raise ValueError(
                f"Missing or invalid field: {field}"
            )

    question_id = item["id"]
    question_text = normalize(item["question"])

    if question_id in ids:
        raise ValueError(
            f"Duplicate ID: {question_id}"
        )

    if question_text in question_texts:
        raise ValueError(
            f"Duplicate question: {question_id}"
        )

    ids.add(question_id)
    question_texts.add(question_text)


# Validate category distribution.

category_counts = Counter(
    item["category"]
    for item in questions
)

if dict(category_counts) != EXPECTED_CATEGORIES:
    raise ValueError(
        f"Unexpected category distribution: "
        f"{category_counts}"
    )


# Compare with previous evaluation datasets.

previous_questions = set()

for filename in PREVIOUS_DATASETS:

    path = EVALUATION_FOLDER / filename

    if not path.exists():
        raise FileNotFoundError(path)

    previous_data = json.loads(
        path.read_text(encoding="utf-8-sig")
    )

    for item in previous_data:
        previous_questions.add(
            normalize(item["question"])
        )

    print(
        f"Previous dataset checked: {filename} "
        f"({len(previous_data)} questions)"
    )

overlapping_questions = (
    question_texts & previous_questions
)

if overlapping_questions:
    raise ValueError(
        f"Duplicate previous questions: "
        f"{overlapping_questions}"
    )


# Final report.

print("\nCategory distribution:")

for category, count in category_counts.items():
    print(f"  {category}: {count}")

print(f"\nTotal questions: {len(questions)}")
print(f"Unique IDs: {len(ids)}")
print(f"Unique questions: {len(question_texts)}")
print("Duplicate IDs: 0")
print("Duplicate questions: 0")
print("Exact duplicates from previous datasets: 0")
print("Category distribution: PASSED")
print("Required fields: PASSED")

print("\nDATASET VALIDATION PASSED")
