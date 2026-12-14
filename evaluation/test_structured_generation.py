import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evidence_extractor import EvidenceExtractor
from structured_answer_generator import StructuredAnswerGenerator

CONTEXT_PATH = (
    ROOT / "evaluation" /
    "answer_quality_context_dev.local.json"
)


def main():

    with open(CONTEXT_PATH, encoding="utf-8") as file:
        dataset = json.load(file)

    test_ids = ["AQ001", "AQ007", "AQ008"]

    extractor = EvidenceExtractor()
    generator = StructuredAnswerGenerator()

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

        extraction_time = time.perf_counter() - start

        print("\nSTAGE 1: EXTRACTED EVIDENCE\n")
        print(evidence)

        start = time.perf_counter()

        answer = generator.generate(
            question=item["question"],
            sources=item["sources"],
            evidence=evidence
        )

        generation_time = time.perf_counter() - start

        total_time = extraction_time + generation_time
        word_count = len(answer.split())

        print("\nSTAGE 2: STRUCTURED ANSWER\n")
        print(answer)

        print("\nPERFORMANCE")
        print(f"Extraction time: {extraction_time:.2f} s")
        print(f"Generation time: {generation_time:.2f} s")
        print(f"Total time: {total_time:.2f} s")
        print(f"Word count: {word_count}")
        print(f"Within 120 words: {word_count <= 120}")

    print("\nSTRUCTURED GENERATION TEST COMPLETE")


if __name__ == "__main__":
    main()