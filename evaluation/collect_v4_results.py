
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hybrid_search_v4 import HybridRetriever

EVALUATION_DIR = ROOT / "evaluation"

SPLIT_PATH = EVALUATION_DIR / "dataset_split.json"
PREVIOUS_RESULTS_PATH = EVALUATION_DIR / "retrieval_results_v3.json"
PREVIOUS_ANNOTATIONS_PATH = (
    EVALUATION_DIR / "pooled_annotations_v3.local.json"
)

RESULTS_PATH = EVALUATION_DIR / "retrieval_results_v4.json"
CANDIDATES_PATH = EVALUATION_DIR / "pooled_candidates_v4.local.json"

TOP_K = 3


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False,
        )


def main():

    dataset_split = load_json(SPLIT_PATH)
    questions = dataset_split["development"]

    previous_results = {
        question["id"]: question
        for question in load_json(PREVIOUS_RESULTS_PATH)
    }

    previous_annotations = load_json(
        PREVIOUS_ANNOTATIONS_PATH
    )

    existing_labels = {}

    for question in previous_annotations:
        for candidate in question["candidates"]:

            label = candidate["relevant"]

            if isinstance(label, bool):
                existing_labels[
                    (question["id"], candidate["chunk_id"])
                ] = label

    retriever = HybridRetriever()

    retrieval_results = []
    pooled_candidates = []

    total_candidates = 0
    reused_labels = 0
    new_candidates = 0

    rng = random.Random(42)

    experiment_start = time.perf_counter()

    for index, question in enumerate(questions, start=1):

        question_id = question["id"]
        question_text = question["question"]

        print("\n" + "=" * 70)
        print(
            f"[{index}/{len(questions)}] "
            f"{question_id}: {question_text}"
        )

        previous = previous_results[question_id]

        semantic_ids = previous["semantic_ids"]
        hybrid_ids = previous["hybrid_ids"]
        hybrid_v2_ids = previous["hybrid_v2_ids"]
        hybrid_v3_ids = previous["hybrid_v3_ids"]

        # Run Hybrid V4
        start = time.perf_counter()

        v4_results = retriever.hybrid_search(
            question_text,
            top_k=TOP_K,
        )

        elapsed = time.perf_counter() - start

        hybrid_v4_ids = [
            result["id"]
            for result in v4_results
        ]

        if len(hybrid_v4_ids) != TOP_K:
            raise ValueError(
                f"Expected {TOP_K} results for {question_id}"
            )

        rewritten_query = retriever.last_rewritten_query

        print(f"Rewritten query: {rewritten_query}")
        print(f"Hybrid V4: {hybrid_v4_ids}")
        print(f"Retrieval time: {elapsed:.2f} seconds")

        retrieval_results.append({
            "id": question_id,
            "category": question["category"],
            "question": question_text,
            "rewritten_query": rewritten_query,
            "semantic_ids": semantic_ids,
            "hybrid_ids": hybrid_ids,
            "hybrid_v2_ids": hybrid_v2_ids,
            "hybrid_v3_ids": hybrid_v3_ids,
            "hybrid_v4_ids": hybrid_v4_ids,
            "hybrid_v4_latency_seconds": elapsed,
        })

        # Combine candidates from all five methods
        candidate_ids = sorted(
            set(semantic_ids)
            | set(hybrid_ids)
            | set(hybrid_v2_ids)
            | set(hybrid_v3_ids)
            | set(hybrid_v4_ids)
        )

        rng.shuffle(candidate_ids)

        candidates = []

        for chunk_id in candidate_ids:

            chunk = retriever.chunks_by_id[chunk_id]
            metadata = chunk["metadata"]

            label = existing_labels.get(
                (question_id, chunk_id)
            )

            total_candidates += 1

            if isinstance(label, bool):
                reused_labels += 1
            else:
                new_candidates += 1

            candidates.append({
                "chunk_id": chunk_id,
                "title": metadata["title"],
                "page_number": metadata["page_number"],
                "text": chunk["text"],
                "relevant": label,
            })

        pooled_candidates.append({
            "id": question_id,
            "category": question["category"],
            "question": question_text,
            "candidates": candidates,
        })

    total_elapsed = time.perf_counter() - experiment_start

    save_json(RESULTS_PATH, retrieval_results)
    save_json(CANDIDATES_PATH, pooled_candidates)

    average_latency = sum(
        result["hybrid_v4_latency_seconds"]
        for result in retrieval_results
    ) / len(retrieval_results)

    print("\n" + "=" * 70)
    print("HYBRID V4 — CANDIDATE COLLECTION COMPLETE")
    print("=" * 70)

    print(f"Development questions: {len(questions)}")
    print("Retrieval methods: 5")
    print(f"Retrieval depth: {TOP_K}")
    print(f"Unique question-passage pairs: {total_candidates}")
    print(f"Previously annotated pairs: {reused_labels}")
    print(f"New pairs requiring annotation: {new_candidates}")
    print("Held-out questions evaluated: 0")

    print(
        f"Average V4 retrieval time: "
        f"{average_latency:.2f} seconds"
    )

    print(
        f"Total experiment time: "
        f"{total_elapsed:.2f} seconds"
    )

    print(f"\nRetrieval results saved to: {RESULTS_PATH}")
    print(f"Candidate pool saved to: {CANDIDATES_PATH}")


if __name__ == "__main__":
    main()
