
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

from hybrid_search_v5 import HybridRetriever


EVALUATION_DIR = ROOT / "evaluation"

SPLIT_PATH = EVALUATION_DIR / "dataset_split.json"

PREVIOUS_RESULTS_PATH = (
    EVALUATION_DIR / "retrieval_results_v4.json"
)

PREVIOUS_ANNOTATIONS_PATH = (
    EVALUATION_DIR / "pooled_annotations_v4.local.json"
)

RESULTS_PATH = (
    EVALUATION_DIR / "retrieval_results_v5.json"
)

CANDIDATES_PATH = (
    EVALUATION_DIR / "pooled_candidates_v5.local.json"
)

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
            ensure_ascii=False,
        )


def main():

    dataset_split = load_json(SPLIT_PATH)

    development_questions = dataset_split["development"]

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
                    (
                        question["id"],
                        candidate["chunk_id"],
                    )
                ] = label

    print("\nInitializing Hybrid V5...")

    retriever = HybridRetriever()

    retrieval_results = []
    pooled_candidates = []

    random_generator = random.Random(42)

    total_candidates = 0
    reused_annotations = 0
    new_annotations = 0

    latencies = []

    print("\nCOLLECTING HYBRID V5 RESULTS")
    print("=" * 70)

    for index, question in enumerate(
        development_questions,
        start=1,
    ):

        question_id = question["id"]
        question_text = question["question"]

        print(
            f"\n[{index}/{len(development_questions)}] "
            f"{question_id}"
        )

        print(f"Question: {question_text}")

        previous = previous_results[question_id]

        start_time = time.perf_counter()

        v5_results = retriever.hybrid_search(
            question_text,
            top_k=TOP_K,
        )

        latency = time.perf_counter() - start_time

        latencies.append(latency)

        v5_ids = [
            result["id"]
            for result in v5_results
        ]

        if len(v5_ids) != TOP_K:
            raise ValueError(
                f"Expected {TOP_K} results for {question_id}"
            )

        step_back_query = retriever.last_step_back_query

        print(f"Step-back query: {step_back_query}")

        print(f"Hybrid V5 IDs: {v5_ids}")

        print(f"Retrieval latency: {latency:.2f} seconds")

        result = {
            **previous,
            "step_back_query": step_back_query,
            "hybrid_v5_latency_seconds": latency,
            "hybrid_v5_ids": v5_ids,
        }

        retrieval_results.append(result)

        candidate_ids = sorted(
            set(
                previous["semantic_ids"]
                + previous["hybrid_ids"]
                + previous["hybrid_v2_ids"]
                + previous["hybrid_v3_ids"]
                + previous["hybrid_v4_ids"]
                + v5_ids
            )
        )

        random_generator.shuffle(candidate_ids)

        candidates = []

        for chunk_id in candidate_ids:

            chunk = retriever.chunks_by_id[chunk_id]

            metadata = chunk["metadata"]

            label = existing_labels.get(
                (question_id, chunk_id)
            )

            if label is None:
                new_annotations += 1
            else:
                reused_annotations += 1

            candidates.append({
                "chunk_id": chunk_id,
                "title": metadata["title"],
                "page_number": metadata["page_number"],
                "text": chunk["text"],
                "relevant": label,
            })

            total_candidates += 1

        pooled_candidates.append({
            "id": question_id,
            "category": question["category"],
            "question": question_text,
            "candidates": candidates,
        })

    save_json(
        retrieval_results,
        RESULTS_PATH,
    )

    save_json(
        pooled_candidates,
        CANDIDATES_PATH,
    )

    print("\n" + "=" * 70)
    print("HYBRID V5 COLLECTION SUMMARY")
    print("=" * 70)

    print(
        f"Development questions: "
        f"{len(development_questions)}"
    )

    print("Retrieval configurations: 6")

    print(f"Retrieval depth: {TOP_K}")

    print(
        f"Unique question-passage pairs: "
        f"{total_candidates}"
    )

    print(
        f"Reused annotations: "
        f"{reused_annotations}"
    )

    print(
        f"New annotations required: "
        f"{new_annotations}"
    )

    print("Held-out questions processed: 0")

    print(
        f"Average V5 retrieval latency: "
        f"{sum(latencies) / len(latencies):.2f} seconds"
    )

    print(
        f"Total V5 retrieval time: "
        f"{sum(latencies):.2f} seconds"
    )

    print(f"\nRetrieval results saved to:\n{RESULTS_PATH}")

    print(f"\nPooled candidates saved to:\n{CANDIDATES_PATH}")


if __name__ == "__main__":
    main()
