import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hybrid_search import HybridRetriever


EVALUATION_DIR = ROOT / "evaluation"

QUESTIONS_PATH = EVALUATION_DIR / "questions.json"
ANNOTATIONS_PATH = EVALUATION_DIR / "annotations.local.json"

RESULTS_PATH = (
    EVALUATION_DIR / "retrieval_results.json"
)

POOL_PATH = (
    EVALUATION_DIR / "pooled_candidates.local.json"
)

TOP_K = 3


def load_existing_labels():

    labels = {}

    if not ANNOTATIONS_PATH.exists():
        return labels

    with open(ANNOTATIONS_PATH, encoding="utf-8") as file:
        annotations = json.load(file)

    for item in annotations:

        for candidate in item["candidates"]:

            label = candidate["relevant"]

            if label is not None:

                key = (
                    item["id"],
                    candidate["chunk_id"]
                )

                labels[key] = label

    return labels


def main():

    with open(QUESTIONS_PATH, encoding="utf-8") as file:
        questions = json.load(file)

    existing_labels = load_existing_labels()

    print(f"Loaded {len(questions)} questions")
    print(f"Existing annotations: {len(existing_labels)}")

    retriever = HybridRetriever()

    retrieval_results = []
    pooled_candidates = []

    total_candidates = 0
    reused_labels = 0

    for item in questions:

        question_id = item["id"]
        question = item["question"]

        # V1: Original semantic retrieval
        semantic_ids = retriever.semantic_search(
            question,
            top_k=TOP_K
        )

        # V2: Hybrid retrieval
        hybrid_results = retriever.hybrid_search(
            question,
            top_k=TOP_K
        )

        hybrid_ids = [
            result["id"]
            for result in hybrid_results
        ]

        # Preserve original ranked results
        retrieval_results.append({
            "id": question_id,
            "category": item["category"],
            "question": question,
            "semantic_ids": semantic_ids,
            "hybrid_ids": hybrid_ids
        })

        # Merge and deduplicate candidates
        candidate_ids = sorted(
            set(semantic_ids + hybrid_ids)
        )

        # Hide retrieval method and ranking
        random.Random(42).shuffle(candidate_ids)

        candidates = []

        for chunk_id in candidate_ids:

            chunk = retriever.chunks_by_id[chunk_id]

            key = (question_id, chunk_id)

            label = existing_labels.get(key)

            if label is not None:
                reused_labels += 1

            candidates.append({
                "chunk_id": chunk_id,
                "title": chunk["metadata"]["title"],
                "page_number": chunk["metadata"]["page_number"],
                "text": chunk["text"],
                "relevant": label
            })

        pooled_candidates.append({
            "id": question_id,
            "category": item["category"],
            "question": question,
            "candidates": candidates
        })

        total_candidates += len(candidates)

        overlap = len(
            set(semantic_ids) & set(hybrid_ids)
        )

        print(
            f"{question_id}: "
            f"{len(candidates)} unique passages | "
            f"Overlap: {overlap}",
            flush=True
        )

    with open(
        RESULTS_PATH, "w", encoding="utf-8"
    ) as file:

        json.dump(
            retrieval_results,
            file,
            indent=2,
            ensure_ascii=False
        )

    with open(
        POOL_PATH, "w", encoding="utf-8"
    ) as file:

        json.dump(
            pooled_candidates,
            file,
            indent=2,
            ensure_ascii=False
        )

    remaining = total_candidates - reused_labels

    print("\n" + "=" * 60)
    print("RETRIEVAL COLLECTION COMPLETED")
    print("=" * 60)

    print(f"Questions: {len(questions)}")
    print(f"Retrieval methods: 2")
    print(f"Top K: {TOP_K}")

    print(f"Unique candidate pairs: {total_candidates}")
    print(f"Reused annotations: {reused_labels}")
    print(f"Remaining annotations: {remaining}")

    reduction = (
        1 - total_candidates / 874
    ) * 100

    print(f"Candidate pool reduction: {reduction:.2f}%")

    print(f"\nRankings saved to: {RESULTS_PATH}")
    print(f"Candidate pool saved to: {POOL_PATH}")


if __name__ == "__main__":
    main()
