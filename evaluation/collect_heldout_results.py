
import json
import sys
import time
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hybrid_search_v5 import HybridRetriever


EVALUATION_DIR = ROOT / "evaluation"

SPLIT_PATH = EVALUATION_DIR / "dataset_split.json"

RESULTS_PATH = (
    EVALUATION_DIR / "heldout_retrieval_results.json"
)

POOL_PATH = (
    EVALUATION_DIR / "heldout_candidates.local.json"
)

TOP_K = 3
RUNS = 3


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

    questions = dataset_split["held_out"]

    development_ids = {
        question["id"]
        for question in dataset_split["development"]
    }

    heldout_ids = {
        question["id"]
        for question in questions
    }

    if len(questions) != 32:
        raise ValueError(
            "Expected 32 held-out questions."
        )

    if len(heldout_ids) != len(questions):
        raise ValueError(
            "Duplicate held-out question IDs."
        )

    if development_ids.intersection(heldout_ids):
        raise ValueError(
            "Development and held-out datasets overlap."
        )

    print("HELD-OUT RETRIEVAL EVALUATION")
    print("=" * 75)

    print(f"Held-out questions: {len(questions)}")
    print(f"Repeated runs: {RUNS}")
    print(f"Retrieval depth: {TOP_K}")

    print("\nInitializing retrieval system...")

    retriever = HybridRetriever()

    warmup_question = (
        "What are the main components of GIS?"
    )

    print("\nWarming up retrieval models...")

    retriever.semantic_search(
        warmup_question,
        top_k=TOP_K,
    )

    retriever.hybrid_search(
        warmup_question,
        top_k=TOP_K,
    )

    print("Warm-up completed.")

    all_runs = []

    candidate_pool = {
        question["id"]: set()
        for question in questions
    }

    for run_number in range(1, RUNS + 1):

        print("\n" + "=" * 75)

        print(
            f"HELD-OUT RUN {run_number}/{RUNS}"
        )

        print("=" * 75)

        run_results = []

        for index, question in enumerate(
            questions,
            start=1,
        ):

            question_id = question["id"]
            question_text = question["question"]

            result = {
                "id": question_id,
                "category": question["category"],
                "question": question_text,
            }

            # Alternate method execution order.
            if (run_number + index) % 2 == 0:

                method_order = [
                    "semantic",
                    "hybrid_v5",
                ]

            else:

                method_order = [
                    "hybrid_v5",
                    "semantic",
                ]

            for method in method_order:

                start = time.perf_counter()

                if method == "semantic":

                    chunk_ids = retriever.semantic_search(
                        question_text,
                        top_k=TOP_K,
                    )

                else:

                    passages = retriever.hybrid_search(
                        question_text,
                        top_k=TOP_K,
                    )

                    chunk_ids = [
                        passage["id"]
                        for passage in passages
                    ]

                latency = time.perf_counter() - start

                if (
                    len(chunk_ids) != TOP_K
                    or len(set(chunk_ids)) != TOP_K
                ):
                    raise ValueError(
                        f"Invalid retrieval results: "
                        f"{question_id}, {method}"
                    )

                candidate_pool[question_id].update(
                    chunk_ids
                )

                result[method] = {
                    "chunk_ids": chunk_ids,
                    "latency_seconds": latency,
                }

                if method == "hybrid_v5":

                    result["step_back_query"] = (
                        retriever.last_step_back_query
                    )

            run_results.append(result)

            print(
                f"[{index}/{len(questions)}] "
                f"{question_id} | "
                f"Semantic: "
                f"{result['semantic']['latency_seconds']:.3f}s | "
                f"V5: "
                f"{result['hybrid_v5']['latency_seconds']:.3f}s"
            )

        all_runs.append({
            "run": run_number,
            "results": run_results,
        })

        # Save completed runs to preserve progress.
        save_json(
            {
                "subset": "held_out",
                "question_count": len(questions),
                "planned_runs": RUNS,
                "completed_runs": len(all_runs),
                "top_k": TOP_K,
                "run_results": all_runs,
            },
            RESULTS_PATH,
        )

    # Calculate ranking stability and latency.
    summary = {}

    for method in ["semantic", "hybrid_v5"]:

        exact_matches = 0
        selection_matches = 0
        latencies = []

        for run in all_runs:

            latencies.extend([
                result[method]["latency_seconds"]
                for result in run["results"]
            ])

        for question_index in range(len(questions)):

            rankings = [
                run["results"][question_index]
                [method]["chunk_ids"]
                for run in all_runs
            ]

            if all(
                ranking == rankings[0]
                for ranking in rankings
            ):
                exact_matches += 1

            if all(
                set(ranking) == set(rankings[0])
                for ranking in rankings
            ):
                selection_matches += 1

        summary[method] = {
            "exact_ranking_matches": exact_matches,

            "exact_ranking_stability_percent":
                exact_matches / len(questions) * 100,

            "passage_selection_matches":
                selection_matches,

            "passage_selection_stability_percent":
                selection_matches / len(questions) * 100,

            "mean_latency_seconds":
                statistics.mean(latencies),

            "median_latency_seconds":
                statistics.median(latencies),

            "minimum_latency_seconds":
                min(latencies),

            "maximum_latency_seconds":
                max(latencies),
        }

    # Check Step-back query reproducibility.
    changed_query_ids = []

    for question_index, question in enumerate(questions):

        queries = [
            run["results"][question_index]
            ["step_back_query"]
            for run in all_runs
        ]

        if not all(
            query == queries[0]
            for query in queries
        ):

            changed_query_ids.append(question["id"])

    stable_queries = (
        len(questions) - len(changed_query_ids)
    )

    query_stability = {
        "stable_queries": stable_queries,

        "total_questions": len(questions),

        "stability_percent":
            stable_queries / len(questions) * 100,

        "changed_question_ids": changed_query_ids,
    }

    # Create a blinded annotation pool.
    print("\nCreating blinded annotation pool...")

    rng = random.Random(42)

    pooled_questions = []

    for question in questions:

        question_id = question["id"]

        chunk_ids = sorted(
            candidate_pool[question_id]
        )

        rng.shuffle(chunk_ids)

        candidates = []

        for chunk_id in chunk_ids:

            chunk = retriever.chunks_by_id[chunk_id]

            metadata = chunk["metadata"]

            candidates.append({
                "chunk_id": chunk_id,
                "title": metadata["title"],
                "page_number": metadata["page_number"],
                "text": chunk["text"],
                "relevant": None,
            })

        pooled_questions.append({
            "id": question_id,
            "category": question["category"],
            "question": question["question"],
            "candidates": candidates,
        })

    total_candidates = sum(
        len(question["candidates"])
        for question in pooled_questions
    )

    output = {
        "subset": "held_out",
        "question_count": len(questions),
        "runs": RUNS,
        "top_k": TOP_K,
        "summary": summary,
        "step_back_query_stability": query_stability,
        "unique_question_passage_pairs":
            total_candidates,
        "run_results": all_runs,
    }

    save_json(output, RESULTS_PATH)

    save_json(pooled_questions, POOL_PATH)

    print("\n" + "=" * 75)
    print("HELD-OUT RETRIEVAL SUMMARY")
    print("=" * 75)

    for method, metrics in summary.items():

        print(f"\nMETHOD: {method}")

        for key, value in metrics.items():

            if isinstance(value, float):

                print(f"{key}: {value:.4f}")

            else:

                print(f"{key}: {value}")

    print("\nSTEP-BACK QUERY STABILITY")
    print("-" * 75)

    for key, value in query_stability.items():

        print(f"{key}: {value}")

    print("\nANNOTATION POOL")
    print("-" * 75)

    print(f"Held-out questions: {len(questions)}")

    print(
        f"Total retrieval operations: "
        f"{len(questions) * RUNS * 2}"
    )

    print(
        f"Unique question-passage pairs: "
        f"{total_candidates}"
    )

    print(
        f"Average candidates per question: "
        f"{total_candidates / len(questions):.2f}"
    )

    print("Previously annotated pairs reused: 0")

    print(
        f"New annotations required: "
        f"{total_candidates}"
    )

    print(f"\nRetrieval results saved to:\n{RESULTS_PATH}")

    print(f"\nAnnotation pool saved to:\n{POOL_PATH}")


if __name__ == "__main__":
    main()
