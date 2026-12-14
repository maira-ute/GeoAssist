import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent

QUESTIONS_PATH = ROOT / "questions.json"
OUTPUT_PATH = ROOT / "dataset_split.json"


# Previously inspected questions and closely
# related GIS concepts.
DEVELOPMENT_IDS = {
    # GIS fundamentals and data models
    "Q001", "Q002", "Q003", "Q004", "Q007",

    # UTM and coordinate systems
    "Q011", "Q012", "Q013", "Q018",

    # Kriging and spatial interpolation
    "Q023", "Q024", "Q025", "Q035", "Q044",

    # MAUP and related spatial analysis issues
    "Q033", "Q039",

    # Buffer analysis and practical applications
    "Q021", "Q042"
}


def main():

    with open(QUESTIONS_PATH, encoding="utf-8") as file:
        questions = json.load(file)

    development = []
    held_out = []

    for item in questions:

        if item["id"] in DEVELOPMENT_IDS:
            development.append(item)
        else:
            held_out.append(item)

    dataset_split = {
        "development": development,
        "held_out": held_out
    }

    with open(
        OUTPUT_PATH, "w", encoding="utf-8"
    ) as file:

        json.dump(
            dataset_split,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("DATASET SPLIT COMPLETED")
    print(f"Total questions: {len(questions)}")
    print(f"Development questions: {len(development)}")
    print(f"Held-out questions: {len(held_out)}")

    print("\nDevelopment question IDs:")

    print(", ".join(
        item["id"] for item in development
    ))

    print("\nHeld-out question IDs:")

    print(", ".join(
        item["id"] for item in held_out
    ))

    print(f"\nSaved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
