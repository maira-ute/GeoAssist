
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent

sys.path.insert(0, str(PROJECT_ROOT))

from search_knowledge import search_knowledge

QUESTIONS_PATH = ROOT / "answer_quality_questions.json"

OUTPUT_PATH = ROOT / "answer_quality_context_dev.local.json"

TOP_K = 3


def main():
    with open(QUESTIONS_PATH, encoding="utf-8") as file:
        questions = json.load(file)

    development_questions = [
        item for item in questions
        if item["subset"] == "development"
    ]

    if len(development_questions) != 8:
        raise ValueError("Expected 8 development questions")

    if OUTPUT_PATH.exists():
        raise FileExistsError(
            "Fixed context already exists. "
            "Do not overwrite it during the experiment."
        )

    results = []

    print("=" * 65)
    print("GEOASSIST - FIXED ANSWER QUALITY CONTEXT")
    print("=" * 65)

    print(f"\nDevelopment questions: {len(development_questions)}")
    print(f"Retrieval depth: {TOP_K}")
    print("Retrieval method: original semantic search")

    for index, item in enumerate(development_questions, start=1):
        question_id = item["id"]
        question = item["question"]

        print(f"\n[{index}/8] {question_id}: {question}")

        start_time = time.perf_counter()

        retrieved = search_knowledge(
            question,
            top_k=TOP_K
        )

        latency = time.perf_counter() - start_time

        chunk_ids = retrieved["ids"][0]
        documents = retrieved["documents"][0]
        metadatas = retrieved["metadatas"][0]
        distances = retrieved["distances"][0]

        if not (
            len(chunk_ids)
            == len(documents)
            == len(metadatas)
            == len(distances)
            == TOP_K
        ):
            raise ValueError(
                f"{question_id}: incomplete retrieval results"
            )

        if len(set(chunk_ids)) != TOP_K:
            raise ValueError(
                f"{question_id}: duplicate retrieved passages"
            )

        sources = []

        for rank, (
            chunk_id,
            document,
            metadata,
            distance
        ) in enumerate(
            zip(
                chunk_ids,
                documents,
                metadatas,
                distances
            ),
            start=1
        ):
            source = {
                "source_number": rank,
                "chunk_id": chunk_id,
                "text": document,
                "metadata": metadata,
                "distance": float(distance)
            }

            sources.append(source)

            print(
                f"  Source {rank}: "
                f"{metadata.get('title', 'Unknown title')} | "
                f"PDF page {metadata.get('page_number', 'Unknown')} | "
                f"Distance: {distance:.4f}"
            )

        results.append({
            "id": question_id,
            "subset": item["subset"],
            "category": item["category"],
            "question": question,
            "expected_elements": item["expected_elements"],
            "retrieval_latency_seconds": latency,
            "sources": sources
        })

    output = {
        "subset": "development",
        "retrieval_method": "semantic",
        "question_count": len(results),
        "top_k": TOP_K,
        "results": results
    }

    temporary_path = OUTPUT_PATH.with_suffix(".tmp")

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(
            output,
            file,
            indent=2,
            ensure_ascii=False
        )

    temporary_path.replace(OUTPUT_PATH)

    total_passages = sum(
        len(item["sources"]) for item in results
    )

    unique_chunks = {
        source["chunk_id"]
        for item in results
        for source in item["sources"]
    }

    print("\n" + "=" * 65)
    print("CONTEXT PREPARATION COMPLETE")
    print("=" * 65)

    print(f"Development questions: {len(results)}")
    print(f"Retrieved passage occurrences: {total_passages}")
    print(f"Unique retrieved chunks: {len(unique_chunks)}")
    print("Held-out questions processed: 0")
    print(f"Output file: {OUTPUT_PATH}")
    print("=" * 65)


if __name__ == "__main__":
    main()
