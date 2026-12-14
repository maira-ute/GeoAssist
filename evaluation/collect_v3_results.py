
import json
import random
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hybrid_search_v3 import HybridRetriever


EVALUATION_DIR = ROOT / "evaluation"

SPLIT_PATH = EVALUATION_DIR / "dataset_split.json"

PREVIOUS_RESULTS_PATH = (
    EVALUATION_DIR / "retrieval_results_v2.json"
)

PREVIOUS_ANNOTATIONS_PATH = (
    EVALUATION_DIR / "pooled_annotations_v2.local.json"
)

RESULTS_PATH = (
    EVALUATION_DIR / "retrieval_results_v3.json"
)

CANDIDATES_PATH = (
    EVALUATION_DIR / "pooled_candidates_v3.local.json"
)

TOP_K = 3
RANDOM_SEED = 42


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )


def main():

    print("\nHYBRID V3 — DEVELOPMENT EVALUATION")
    print("=" * 60)

    # Load development questions only
    dataset_split = load_json(SPLIT_PATH)
    questions = dataset_split["development"]

    # Load previous retrieval results
    previous_results = {
        item["id"]: item
        for item in load_json(PREVIOUS_RESULTS_PATH)
    }

    # Load previous relevance annotations
    previous_annotations = load_json(
        PREVIOUS_ANNOTATIONS_PATH
    )

    annotation_lookup = {}

    for item in previous_annotations:

        question_id = item["id"]

        for candidate in item["candidates"]:

            relevance = candidate["relevant"]

            if isinstance(relevance, bool):

                annotation_lookup[
                    (
                        question_id,
                        candidate["chunk_id"]
                    )
                ] = relevance

    print(
        f"Development questions: {len(questions)}"
    )

    print(
        f"Existing annotations: {len(annotation_lookup)}"
    )

    # Initialize Hybrid V3 once
    retriever = HybridRetriever()

    retrieval_results = []
    pooled_candidates = []

    total_candidates = 0
    reused_annotations = 0
    new_annotations = 0

    rng = random.Random(RANDOM_SEED)

    for index, item in enumerate(questions, start=1):

        question_id = item["id"]
        question = item["question"]
        category = item["category"]

        print(
            f"\n[{index}/{len(questions)}] "
            f"{question_id}: {question}"
        )

        previous = previous_results[question_id]

        # Preserve previous rankings
        semantic_ids = previous["semantic_ids"]
        hybrid_ids = previous["hybrid_ids"]
        hybrid_v2_ids = previous["hybrid_v2_ids"]

        # Retrieve Hybrid V3 results
        hybrid_v3_results = retriever.hybrid_search(
            question,
            top_k=TOP_K
        )

        hybrid_v3_ids = [
            result["id"]
            for result in hybrid_v3_results
        ]

        # Save rankings for all four methods
        retrieval_results.append({
            "id": question_id,
            "category": category,
            "question": question,
            "semantic_ids": semantic_ids,
            "hybrid_ids": hybrid_ids,
            "hybrid_v2_ids": hybrid_v2_ids,
            "hybrid_v3_ids": hybrid_v3_ids
        })

        # Combine and deduplicate retrieved passages
        candidate_ids = sorted(
            set(
                semantic_ids
                + hybrid_ids
                + hybrid_v2_ids
                + hybrid_v3_ids
            )
        )

        # Randomize candidate presentation
        rng.shuffle(candidate_ids)

        candidates = []

        for chunk_id in candidate_ids:

            chunk = retriever.chunks_by_id[chunk_id]
            metadata = chunk["metadata"]

            relevance = annotation_lookup.get(
                (question_id, chunk_id)
            )

            if relevance is None:
                new_annotations += 1
            else:
                reused_annotations += 1

            candidates.append({
                "chunk_id": chunk_id,
                "title": metadata["title"],
                "page_number": metadata["page_number"],
                "text": chunk["text"],
                "relevant": relevance
            })

        total_candidates += len(candidates)

        pooled_candidates.append({
            "id": question_id,
            "category": category,
            "question": question,
            "candidates": candidates
        })

        print(f"Hybrid V3 results: {hybrid_v3_ids}")

        print(
            f"Unique pooled candidates: "
            f"{len(candidates)}"
        )

    # Save experiment results
    save_json(RESULTS_PATH, retrieval_results)

    save_json(CANDIDATES_PATH, pooled_candidates)

    print("\nCOLLECTION SUMMARY")
    print("=" * 60)

    print(f"Development questions: {len(questions)}")
    print("Retrieval methods: 4")
    print(f"Retrieval depth: {TOP_K}")

    print(
        f"Unique question-passage pairs: "
        f"{total_candidates}"
    )

    print(
        f"Reused annotations: {reused_annotations}"
    )

    print(
        f"New annotations required: {new_annotations}"
    )

    print("Held-out questions evaluated: 0")

    print(f"\nRetrieval results saved to: {RESULTS_PATH}")

    print(f"Pooled candidates saved to: {CANDIDATES_PATH}")


if __name__ == "__main__":
    main()
