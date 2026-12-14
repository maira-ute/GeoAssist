
import json
import sys
import time
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hybrid_search_v5 import HybridRetriever


EVALUATION_DIR = ROOT / "evaluation"

SPLIT_PATH = EVALUATION_DIR / "dataset_split.json"

ANNOTATIONS_PATH = (
    EVALUATION_DIR / "pooled_annotations_v6.local.json"
)

OUTPUT_PATH = (
    EVALUATION_DIR / "retrieval_stability_results.json"
)

TOP_K = 3
RUNS = 3


def load_json(path):

    with open(path, encoding="utf-8") as file:
        return json.load(file)


def calculate_metrics(question_id, chunk_ids, labels):

    relevance = []

    for chunk_id in chunk_ids:

        key = (question_id, chunk_id)

        if key not in labels:
            return None

        relevance.append(labels[key])

    precision = sum(relevance) / TOP_K

    reciprocal_rank = 0.0

    for rank, relevant in enumerate(
        relevance,
        start=1,
    ):

        if relevant:
            reciprocal_rank = 1 / rank
            break

    return {
        "precision_at_3": precision,
        "mrr_at_3": reciprocal_rank,
    }


def main():

    dataset_split = load_json(SPLIT_PATH)

    questions = dataset_split["development"]

    annotations = load_json(ANNOTATIONS_PATH)

    labels = {}

    for question in annotations:

        for candidate in question["candidates"]:

            label = candidate["relevant"]

            if isinstance(label, bool):

                labels[
                    (
                        question["id"],
                        candidate["chunk_id"],
                    )
                ] = label

    print("Initializing retrieval system...")

    retriever = HybridRetriever()

    # Warm up both retrieval methods.
    # This query is not included in the evaluation.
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
    missing_annotations = set()

    for run_number in range(1, RUNS + 1):

        print("\n" + "=" * 75)
        print(f"RETRIEVAL RUN {run_number}/{RUNS}")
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
                "question": question_text,
            }

            # Alternate method order to reduce
            # systematic timing-order effects.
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

                metrics = calculate_metrics(
                    question_id,
                    chunk_ids,
                    labels,
                )

                for chunk_id in chunk_ids:

                    if (question_id, chunk_id) not in labels:

                        missing_annotations.add(
                            (question_id, chunk_id)
                        )

                result[method] = {
                    "chunk_ids": chunk_ids,
                    "latency_seconds": latency,
                    "metrics": metrics,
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

    print("\n" + "=" * 75)
    print("RETRIEVAL STABILITY SUMMARY")
    print("=" * 75)

    summary = {}

    for method in ["semantic", "hybrid_v5"]:

        exact_matches = 0
        selection_matches = 0

        latencies = []

        run_precision = []
        run_mrr = []

        for run in all_runs:

            results = run["results"]

            latencies.extend([
                result[method]["latency_seconds"]
                for result in results
            ])

            metrics = [
                result[method]["metrics"]
                for result in results
            ]

            # Do not calculate aggregate metrics
            # from incomplete relevance labels.
            if all(metric is not None for metric in metrics):

                run_precision.append(
                    statistics.mean([
                        metric["precision_at_3"]
                        for metric in metrics
                    ])
                )

                run_mrr.append(
                    statistics.mean([
                        metric["mrr_at_3"]
                        for metric in metrics
                    ])
                )

            else:

                run_precision.append(None)
                run_mrr.append(None)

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

        method_summary = {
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

            "precision_per_run": run_precision,
            "mrr_per_run": run_mrr,
        }

        if all(value is not None for value in run_precision):

            method_summary["mean_precision_at_3"] = (
                statistics.mean(run_precision)
            )

            method_summary["precision_std_dev"] = (
                statistics.stdev(run_precision)
            )

            method_summary["mean_mrr_at_3"] = (
                statistics.mean(run_mrr)
            )

            method_summary["mrr_std_dev"] = (
                statistics.stdev(run_mrr)
            )

        summary[method] = method_summary

        print(f"\nMETHOD: {method}")

        for key, value in method_summary.items():

            if isinstance(value, float):
                print(f"{key}: {value:.4f}")
            else:
                print(f"{key}: {value}")

    # Step-back query consistency across all runs.
    stable_queries = 0
    changed_query_ids = []

    for question_index, question in enumerate(questions):

        rewritten_queries = [
            run["results"][question_index]
            ["step_back_query"]
            for run in all_runs
        ]

        if all(
            query == rewritten_queries[0]
            for query in rewritten_queries
        ):
            stable_queries += 1

        else:

            changed_query_ids.append(question["id"])

    query_stability = {
        "stable_queries": stable_queries,
        "total_questions": len(questions),
        "stability_percent":
            stable_queries / len(questions) * 100,
        "changed_question_ids": changed_query_ids,
    }

    print("\nSTEP-BACK QUERY STABILITY")
    print("-" * 75)

    for key, value in query_stability.items():
        print(f"{key}: {value}")

    print("\nANNOTATION COVERAGE")
    print("-" * 75)

    print(
        f"New annotations required: "
        f"{len(missing_annotations)}"
    )

    for question_id, chunk_id in sorted(
        missing_annotations
    ):

        print(f"{question_id}: {chunk_id}")

    output = {
        "subset": "development",
        "question_count": len(questions),
        "runs": RUNS,
        "top_k": TOP_K,
        "summary": summary,
        "step_back_query_stability": query_stability,
        "missing_annotations": [
            {
                "question_id": question_id,
                "chunk_id": chunk_id,
            }
            for question_id, chunk_id
            in sorted(missing_annotations)
        ],
        "run_results": all_runs,
    }

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            output,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print(f"\nResults saved to:\n{OUTPUT_PATH}")


if __name__ == "__main__":
    main()
