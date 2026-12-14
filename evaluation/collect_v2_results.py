
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALUATION = ROOT / "evaluation"

sys.path.insert(0, str(ROOT))

from hybrid_search_v2 import HybridRetriever


SPLIT_PATH = EVALUATION / "dataset_split.json"
ANNOTATIONS_PATH = EVALUATION / "pooled_annotations.local.json"
RESULTS_PATH = EVALUATION / "retrieval_results.json"

V2_RESULTS_PATH = EVALUATION / "retrieval_results_v2.json"
V2_CANDIDATES_PATH = EVALUATION / "pooled_candidates_v2.local.json"

TOP_K = 3


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save_json(data, path):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )


def main():
    dataset_split = load_json(SPLIT_PATH)
    annotations = load_json(ANNOTATIONS_PATH)
    previous_results = load_json(RESULTS_PATH)

    development_questions = dataset_split["development"]

    previous_by_id = {
        question["id"]: question
        for question in previous_results
    }

    existing_labels = {}

    for question in annotations:
        for candidate in question["candidates"]:
            existing_labels[
                (question["id"], candidate["chunk_id"])
            ] = candidate["relevant"]

    retriever = HybridRetriever()

    retrieval_results = []
    pooled_candidates = []

    reused_labels = 0
    new_annotations = 0

    rng = random.Random(42)

    print("\nCOLLECTING HYBRID V2 RESULTS")
    print("=" * 60)

    for index, question in enumerate(
        development_questions, start=1
    ):
        question_id = question["id"]
        question_text = question["question"]

        print(
            f"[{index}/{len(development_questions)}] "
            f"{question_id}: {question_text}"
        )

        previous = previous_by_id[question_id]

        semantic_ids = previous["semantic_ids"]
        hybrid_v1_ids = previous["hybrid_ids"]

        v2_results = retriever.hybrid_search(
            question_text,
            top_k=TOP_K
        )

        hybrid_v2_ids = [
            result["id"]
            for result in v2_results
        ]

        retrieval_results.append({
            "id": question_id,
            "category": question["category"],
            "question": question_text,
            "semantic_ids": semantic_ids,
            "hybrid_ids": hybrid_v1_ids,
            "hybrid_v2_ids": hybrid_v2_ids
        })

        candidate_ids = sorted(
            set(semantic_ids)
            | set(hybrid_v1_ids)
            | set(hybrid_v2_ids)
        )

        rng.shuffle(candidate_ids)

        candidates = []

        for chunk_id in candidate_ids:
            chunk = retriever.chunks_by_id[chunk_id]

            label = existing_labels.get(
                (question_id, chunk_id)
            )

            if label is None:
                new_annotations += 1
            else:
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
            "category": question["category"],
            "question": question_text,
            "candidates": candidates
        })

    save_json(retrieval_results, V2_RESULTS_PATH)
    save_json(pooled_candidates, V2_CANDIDATES_PATH)

    total_candidates = reused_labels + new_annotations

    print("\nCOLLECTION SUMMARY")
    print("=" * 60)

    print(
        f"Development questions: "
        f"{len(development_questions)}"
    )

    print("Retrieval methods: 3")
    print(f"Retrieval depth: {TOP_K}")
    print(f"Unique question-passage pairs: {total_candidates}")
    print(f"Existing annotations reused: {reused_labels}")
    print(f"New annotations required: {new_annotations}")

    print("\nOutput files:")
    print(V2_RESULTS_PATH)
    print(V2_CANDIDATES_PATH)

    print("\nHeld-out questions were not evaluated.")


if __name__ == "__main__":
    main()
