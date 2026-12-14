import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evidence_extractor import EvidenceExtractor

CONTEXT_PATH = (
    ROOT / "evaluation" /
    "answer_quality_context_dev.local.json"
)


def main():

    with open(CONTEXT_PATH, encoding="utf-8") as file:
        dataset = json.load(file)

    test_ids = ["AQ001", "AQ007", "AQ008"]

    extractor = EvidenceExtractor()

    for question_id in test_ids:

        item = next(
            question for question in dataset["results"]
            if question["id"] == question_id
        )

        print("\n" + "=" * 65)
        print(f"Question ID: {question_id}")
        print(f"Question: {item['question']}")
        print("=" * 65)

        start = time.perf_counter()

        evidence = extractor.extract(
            question=item["question"],
            sources=item["sources"]
        )

        elapsed = time.perf_counter() - start

        print("\nEXTRACTED EVIDENCE\n")
        print(evidence)

        print(f"\nExtraction time: {elapsed:.2f} s")

    print("\nEVIDENCE EXTRACTION TEST COMPLETE")


if __name__ == "__main__":
    main()