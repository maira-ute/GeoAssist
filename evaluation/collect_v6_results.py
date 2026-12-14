
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

from hybrid_search_v6 import HybridRetriever


EVALUATION_DIR = ROOT / "evaluation"

SPLIT_PATH = EVALUATION_DIR / "dataset_split.json"

PREVIOUS_RESULTS_PATH = (
    EVALUATION_DIR / "retrieval_results_v5.json"
)

PREVIOUS_ANNOTATIONS_PATH = (
    EVALUATION_DIR / "pooled_annotations_v5.local.json"
)

RESULTS_PATH = (
    EVALUATION_DIR / "retrieval_results_v6.json"
)

CANDIDATES_PATH = (
    EVALUATION_DIR / "pooled_candidates_v6.local.json"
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

    print("\nInitializing Hybrid V6...")

    retriever = HybridRetriever()

    retrieval_results = []
    pooled_candidates = []

    random_generator = random.Random(42)

    total_candidates = 0
    reused_annotations = 0
    new_annotations = 0

    latencies = []
    changed_queries = []

    print("\nCOLLECTING HYBRID V6 RESULTS")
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

        v6_results = retriever.hybrid_search(
            question_text,
            top_k=TOP_K,
        )

        latency = time.perf_counter() - start_time

        latencies.append(latency)

        v6_ids = [
            result["id"]
            for result in v6_results
        ]

        if (
            len(v6_ids) != TOP_K
            or len(set(v6_ids)) != TOP_K
        ):
            raise ValueError(
                f"Expected {TOP_K} unique results "
                f"for {question_id}"
            )

        step_back_query = retriever.last_step_back_query

        query_changed = (
            step_back_query
            != previous["step_back_query"]
        )

        if query_changed:
            changed_queries.append(question_id)

        print(f"Step-back query: {step_back_query}")

        print(
            f"Query changed from V5: {query_changed}"
        )

        print(f"Hybrid V6 IDs: {v6_ids}")

        print(
            f"Retrieval latency: {latency:.2f} seconds"
        )

        result = {
            **previous,
            "step_back_query_v6": step_back_query,
            "step_back_query_changed": query_changed,
            "hybrid_v6_latency_seconds": latency,
            "hybrid_v6_ids": v6_ids,
        }

        retrieval_results.append(result)

        candidate_ids = sorted(
            set(
                previous["semantic_ids"]
                + previous["hybrid_ids"]
                + previous["hybrid_v2_ids"]
                + previous["hybrid_v3_ids"]
                + previous["hybrid_v4_ids"]
                + previous["hybrid_v5_ids"]
                + v6_ids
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
    print("HYBRID V6 COLLECTION SUMMARY")
    print("=" * 70)

    print(
        f"Development questions: "
        f"{len(development_questions)}"
    )

    print("Retrieval configurations: 7")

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
        f"Changed Step-back queries: "
        f"{len(changed_queries)}"
    )

    print(
        f"Questions with changed queries: "
        f"{changed_queries}"
    )

    print(
        f"Average V6 retrieval latency: "
        f"{sum(latencies) / len(latencies):.2f} seconds"
    )

    print(
        f"Total V6 retrieval time: "
        f"{sum(latencies):.2f} seconds"
    )

    print(
        f"\nRetrieval results saved to:\n"
        f"{RESULTS_PATH}"
    )

    print(
        f"\nPooled candidates saved to:\n"
        f"{CANDIDATES_PATH}"
    )


if __name__ == "__main__":
    main()
