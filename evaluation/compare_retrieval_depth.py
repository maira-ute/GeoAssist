
import json
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from search_knowledge import search_knowledge

EVALUATION_DIR = ROOT / "evaluation"

INPUT_PATH = (
    EVALUATION_DIR / "answer_quality_context_dev.local.json"
)

OUTPUT_PATH = (
    EVALUATION_DIR / "retrieval_depth_dev.local.json"
)

TOP_K_VALUES = [3, 5, 8]


def main():

    if OUTPUT_PATH.exists():
        raise FileExistsError(
            f"Output already exists: {OUTPUT_PATH}"
        )

    with open(INPUT_PATH, encoding="utf-8") as file:
        dataset = json.load(file)

    questions = dataset["results"]

    if dataset["subset"] != "development":
        raise ValueError("Only development data is allowed.")

    if len(questions) != 8:
        raise ValueError("Expected eight development questions.")

    results = []

    for question in questions:

        question_id = question["id"]
        question_text = question["question"]

        print("\n" + "=" * 65)
        print(f"{question_id}: {question_text}")
        print("=" * 65)

        start = perf_counter()

        retrieved = search_knowledge(
            question_text,
            top_k=8
        )

        latency = perf_counter() - start

        ids = retrieved["ids"][0]
        documents = retrieved["documents"][0]
        metadatas = retrieved["metadatas"][0]
        distances = retrieved["distances"][0]

        if len(ids) != 8 or len(set(ids)) != 8:
            raise ValueError(
                f"Expected eight unique chunks: {question_id}"
            )

        sources = []

        for index in range(len(ids)):

            sources.append({
                "source_number": index + 1,
                "chunk_id": ids[index],
                "text": documents[index],
                "metadata": metadatas[index],
                "distance": float(distances[index])
            })

        baseline_ids = [
            source["chunk_id"]
            for source in question["sources"]
        ]

        baseline_match = ids[:3] == baseline_ids

        if not baseline_match:
            raise ValueError(
                f"Original Top-3 ranking changed: {question_id}"
            )

        configurations = {}

        for top_k in TOP_K_VALUES:

            configurations[f"top_{top_k}"] = [
                source["chunk_id"]
                for source in sources[:top_k]
            ]

        results.append({
            "id": question_id,
            "category": question["category"],
            "question": question_text,
            "expected_elements": question["expected_elements"],
            "baseline_top_3_match": baseline_match,
            "top_8_retrieval_latency_seconds": round(latency, 4),
            "sources": sources,
            "configurations": configurations
        })

        print(f"Retrieved chunks: {len(sources)}")
        print(f"Original Top-3 match: {baseline_match}")
        print(f"Retrieval time: {latency:.2f} s")

        for source in sources:

            metadata = source["metadata"]

            print(
                f"  Rank {source['source_number']}: "
                f"{source['chunk_id']} | "
                f"Page {metadata['page_number']}"
            )

    output = {
        "experiment": "retrieval_depth_optimization",
        "subset": "development",
        "retrieval_method": "semantic",
        "question_count": len(results),
        "top_k_values": TOP_K_VALUES,
        "results": results
    }

    temporary_path = OUTPUT_PATH.with_suffix(".tmp")

    with open(
        temporary_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_path.replace(OUTPUT_PATH)

    print("\n" + "=" * 65)
    print("RETRIEVAL DEPTH EXPERIMENT COMPLETE")
    print("=" * 65)

    print(f"Development questions: {len(results)}")
    print(f"Top-3 chunk occurrences: {len(results) * 3}")
    print(f"Top-5 chunk occurrences: {len(results) * 5}")
    print(f"Top-8 chunk occurrences: {len(results) * 8}")
    print("Held-out questions processed: 0")
    print(f"Results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
