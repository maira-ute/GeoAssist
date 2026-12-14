import json
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from enhanced_rag_pipeline import EnhancedRAGPipeline

CONTEXT_PATH = (
    ROOT / "evaluation" /
    "answer_quality_context_dev.local.json"
)


def main():

    with open(CONTEXT_PATH, encoding="utf-8") as file:
        dataset = json.load(file)

    test_ids = ["AQ001", "AQ007", "AQ008"]

    pipeline = EnhancedRAGPipeline()

    results = []

    for question_id in test_ids:

        item = next(
            question for question in dataset["results"]
            if question["id"] == question_id
        )

        print("\n" + "=" * 65)
        print(f"Question ID: {question_id}")
        print(f"Question: {item['question']}")
        print("=" * 65)

        result = pipeline.answer(
            question=item["question"],
            sources=item["sources"]
        )

        results.append(result)

        print("\nSTAGE 1: EXTRACTED EVIDENCE\n")
        print(result["extracted_evidence"])

        print("\nSTAGE 2: DRAFT ANSWER\n")
        print(result["draft_answer"])

        print("\nSTAGE 3: VERIFIED ANSWER\n")
        print(result["answer"])

        print("\nPERFORMANCE")

        for stage, latency in result["stage_latencies"].items():
            print(f"{stage}: {latency:.2f} s")

        print(
            f"Total time: "
            f"{result['generation_latency_seconds']:.2f} s"
        )

        print(
            f"Draft word count: "
            f"{len(result['draft_answer'].split())}"
        )

        print(f"Final word count: {result['word_count']}")

        print(
            f"Within 120 words: "
            f"{result['within_word_limit']}"
        )

    print("\n" + "=" * 65)
    print("SUMMARY")
    print("=" * 65)

    average_latency = mean(
        result["generation_latency_seconds"]
        for result in results
    )

    average_words = mean(
        result["word_count"]
        for result in results
    )

    compliance = mean(
        result["within_word_limit"]
        for result in results
    ) * 100

    print(f"Questions tested: {len(results)}")
    print(f"Average latency: {average_latency:.2f} s")
    print(f"Average final word count: {average_words:.2f}")
    print(f"Word limit compliance: {compliance:.2f}%")

    print("\nENHANCED PIPELINE TEST COMPLETE")


if __name__ == "__main__":
    main()