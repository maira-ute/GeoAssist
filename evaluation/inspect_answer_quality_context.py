
import json
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent

CONTEXT_PATH = ROOT / "answer_quality_context_dev.local.json"


def main():
    parser = argparse.ArgumentParser(
        description="Inspect fixed answer quality context"
    )

    parser.add_argument(
        "question_id",
        help="Development question ID, for example AQ001"
    )

    args = parser.parse_args()

    with open(CONTEXT_PATH, encoding="utf-8") as file:
        data = json.load(file)

    question_id = args.question_id.upper()

    question = next(
        (
            item for item in data["results"]
            if item["id"] == question_id
        ),
        None
    )

    if question is None:
        raise ValueError(
            f"Question not found: {question_id}"
        )

    print("=" * 70)
    print("GEOASSIST - EVIDENCE AVAILABILITY INSPECTION")
    print("=" * 70)

    print(f"\nQuestion ID: {question['id']}")
    print(f"Category: {question['category']}")
    print(f"\nQuestion: {question['question']}")

    print("\nEXPECTED ANSWER ELEMENTS")
    print("-" * 70)

    for number, element in enumerate(
        question["expected_elements"],
        start=1
    ):
        print(f"{number}. {element}")

    print("\nFIXED RETRIEVED CONTEXT")

    for source in question["sources"]:
        metadata = source["metadata"]

        print("\n" + "-" * 70)
        print(f"Source {source['source_number']}")
        print(f"Chunk ID: {source['chunk_id']}")
        print(f"Title: {metadata.get('title', 'Unknown')}")
        print(f"PDF page: {metadata.get('page_number', 'Unknown')}")
        print(f"Distance: {source['distance']:.4f}")
        print("-" * 70)
        print(source["text"])

    print("\n" + "=" * 70)
    print("Assess each expected element as:")
    print("SUPPORTED / PARTIALLY SUPPORTED / NOT SUPPORTED")
    print("=" * 70)


if __name__ == "__main__":
    main()
