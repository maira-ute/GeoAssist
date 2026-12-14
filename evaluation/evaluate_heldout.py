
import json
import statistics
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent

RESULTS_PATH = ROOT / "heldout_retrieval_results.json"
ANNOTATIONS_PATH = ROOT / "heldout_annotations.local.json"
SPLIT_PATH = ROOT / "dataset_split.json"
OUTPUT_PATH = ROOT / "heldout_metrics.json"

TOP_K = 3
METHODS = ["semantic", "hybrid_v5"]
EXPECTED_RUNS = 3


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def relative_improvement(baseline, improved):
    if baseline == 0:
        return None
    return (improved - baseline) / baseline * 100


def calculate_metrics(question_id, chunk_ids, labels):
    if len(chunk_ids) != TOP_K:
        raise ValueError(
            f"{question_id}: expected {TOP_K} passages"
        )

    if len(set(chunk_ids)) != TOP_K:
        raise ValueError(
            f"{question_id}: duplicate passages"
        )

    relevance = []

    for chunk_id in chunk_ids:
        key = (question_id, chunk_id)

        if key not in labels:
            raise ValueError(f"Missing annotation: {key}")

        relevance.append(labels[key])

    relevant_count = sum(relevance)

    precision = relevant_count / TOP_K

    reciprocal_rank = next(
        (
            1 / rank
            for rank, relevant in enumerate(relevance, start=1)
            if relevant
        ),
        0.0
    )

    return {
        "precision_at_3": precision,
        "mrr_at_3": reciprocal_rank,
        "relevant_count": relevant_count,
        "irrelevant_count": TOP_K - relevant_count
    }


def summarize(records):
    return {
        "precision_at_3": statistics.mean(
            r["precision_at_3"] for r in records
        ),
        "mrr_at_3": statistics.mean(
            r["mrr_at_3"] for r in records
        ),
        "relevant_count": sum(
            r["relevant_count"] for r in records
        ),
        "irrelevant_count": sum(
            r["irrelevant_count"] for r in records
        ),
        "mean_latency_seconds": statistics.mean(
            r["latency_seconds"] for r in records
        ),
        "median_latency_seconds": statistics.median(
            r["latency_seconds"] for r in records
        )
    }


def main():
    retrieval = load_json(RESULTS_PATH)
    annotations = load_json(ANNOTATIONS_PATH)
    split = load_json(SPLIT_PATH)

    heldout_ids = {
        question["id"] for question in split["held_out"]
    }

    development_ids = {
        question["id"] for question in split["development"]
    }

    if heldout_ids & development_ids:
        raise ValueError("Dataset split overlap detected")

    if len(heldout_ids) != 32:
        raise ValueError("Expected 32 held-out questions")

    if retrieval["subset"] != "held_out":
        raise ValueError("Incorrect evaluation subset")

    if retrieval["top_k"] != TOP_K:
        raise ValueError("Incorrect retrieval depth")

    labels = {}

    for question in annotations:
        question_id = question["id"]

        if question_id not in heldout_ids:
            raise ValueError(
                f"Unexpected annotation question: {question_id}"
            )

        for candidate in question["candidates"]:
            relevant = candidate["relevant"]

            if not isinstance(relevant, bool):
                raise ValueError(
                    f"Unreviewed passage: {question_id}"
                )

            key = (question_id, candidate["chunk_id"])

            if key in labels:
                raise ValueError(f"Duplicate annotation: {key}")

            labels[key] = relevant

    runs = retrieval["run_results"]

    if len(runs) != EXPECTED_RUNS:
        raise ValueError("Expected three retrieval runs")

    if len({run["run"] for run in runs}) != EXPECTED_RUNS:
        raise ValueError("Duplicate run identifiers")

    all_records = defaultdict(list)
    category_records = defaultdict(lambda: defaultdict(list))
    question_records = defaultdict(lambda: defaultdict(list))

    run_summaries = []
    per_question_results = []
    used_labels = set()

    for run in runs:
        run_number = run["run"]
        results = run["results"]

        result_ids = [item["id"] for item in results]

        if (
            set(result_ids) != heldout_ids
            or len(result_ids) != len(heldout_ids)
        ):
            raise ValueError(
                f"Invalid question set in run {run_number}"
            )

        run_records = defaultdict(list)

        for item in results:
            question_id = item["id"]
            category = item["category"]

            question_result = {
                "run": run_number,
                "id": question_id,
                "category": category,
                "question": item["question"]
            }

            for method in METHODS:
                chunk_ids = item[method]["chunk_ids"]

                metrics = calculate_metrics(
                    question_id,
                    chunk_ids,
                    labels
                )

                metrics["latency_seconds"] = item[
                    method
                ]["latency_seconds"]

                metrics["chunk_ids"] = chunk_ids

                used_labels.update(
                    (question_id, chunk_id)
                    for chunk_id in chunk_ids
                )

                run_records[method].append(metrics)
                all_records[method].append(metrics)
                category_records[category][method].append(metrics)
                question_records[question_id][method].append(metrics)

                question_result[method] = metrics

            per_question_results.append(question_result)

        run_summaries.append({
            "run": run_number,
            **{
                method: summarize(run_records[method])
                for method in METHODS
            }
        })

    if used_labels != set(labels):
        raise ValueError(
            "Annotation pool does not match retrieved passages"
        )

    summary = {}

    for method in METHODS:
        summary[method] = summarize(all_records[method])

        for metric in ["precision_at_3", "mrr_at_3"]:
            values = [
                run[method][metric]
                for run in run_summaries
            ]

            summary[method][f"{metric}_std"] = (
                statistics.stdev(values)
            )

    baseline = summary["semantic"]
    improved = summary["hybrid_v5"]

    precision_improvement = relative_improvement(
        baseline["precision_at_3"],
        improved["precision_at_3"]
    )

    mrr_improvement = relative_improvement(
        baseline["mrr_at_3"],
        improved["mrr_at_3"]
    )

    noise_reduction = (
        (
            baseline["irrelevant_count"]
            - improved["irrelevant_count"]
        )
        / baseline["irrelevant_count"] * 100
        if baseline["irrelevant_count"] > 0
        else None
    )

    category_summary = {
        category: {
            method: summarize(records[method])
            for method in METHODS
        }
        for category, records in category_records.items()
    }

    comparison = {
        "improved": [],
        "unchanged": [],
        "degraded": []
    }

    for question_id in sorted(question_records):
        records = question_records[question_id]

        baseline_precision = statistics.mean(
            item["precision_at_3"]
            for item in records["semantic"]
        )

        improved_precision = statistics.mean(
            item["precision_at_3"]
            for item in records["hybrid_v5"]
        )

        difference = improved_precision - baseline_precision

        if difference > 1e-9:
            comparison["improved"].append(question_id)
        elif difference < -1e-9:
            comparison["degraded"].append(question_id)
        else:
            comparison["unchanged"].append(question_id)

    max_precision_improvement = relative_improvement(
        baseline["precision_at_3"], 1.0
    )

    max_mrr_improvement = relative_improvement(
        baseline["mrr_at_3"], 1.0
    )

    precision_target_met = (
        precision_improvement is not None
        and precision_improvement >= 30
    )

    mrr_target_met = (
        mrr_improvement is not None
        and mrr_improvement >= 30
    )

    output = {
        "subset": "held_out",
        "question_count": len(heldout_ids),
        "runs": EXPECTED_RUNS,
        "top_k": TOP_K,
        "annotation_summary": {
            "total": len(labels),
            "relevant": sum(labels.values()),
            "irrelevant": len(labels) - sum(labels.values())
        },
        "summary": summary,
        "relative_improvements_percent": {
            "precision_at_3": precision_improvement,
            "mrr_at_3": mrr_improvement,
            "irrelevant_context_reduction": noise_reduction
        },
        "maximum_possible_improvement_percent": {
            "precision_at_3": max_precision_improvement,
            "mrr_at_3": max_mrr_improvement
        },
        "target_assessment": {
            "precision_30_percent_target_met": precision_target_met,
            "mrr_30_percent_target_met": mrr_target_met
        },
        "question_comparison": comparison,
        "category_summary": category_summary,
        "retrieval_stability": retrieval["summary"],
        "step_back_query_stability": retrieval[
            "step_back_query_stability"
        ],
        "run_summaries": run_summaries,
        "per_question_results": per_question_results
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print("\n" + "=" * 65)
    print("GEOASSIST — FINAL HELD-OUT EVALUATION")
    print("=" * 65)

    print(f"\nQuestions: {len(heldout_ids)}")
    print(f"Retrieval runs: {EXPECTED_RUNS}")
    print(f"Retrieval depth: {TOP_K}")
    print(f"Annotated passages: {len(labels)}")
    print(f"Relevant annotations: {sum(labels.values())}")
    print(f"Irrelevant annotations: {len(labels) - sum(labels.values())}")

    print("\nOVERALL RESULTS")
    print("-" * 65)

    print(
        f"{'Method':<18}"
        f"{'Precision@3':>14}"
        f"{'MRR@3':>12}"
        f"{'Relevant':>10}"
        f"{'Noise':>10}"
    )

    for method in METHODS:
        metrics = summary[method]

        print(
            f"{method:<18}"
            f"{metrics['precision_at_3']:>14.4f}"
            f"{metrics['mrr_at_3']:>12.4f}"
            f"{metrics['relevant_count']:>10}"
            f"{metrics['irrelevant_count']:>10}"
        )

    print("\nRELATIVE IMPROVEMENTS")

    for name, value in output[
        "relative_improvements_percent"
    ].items():
        print(
            f"{name}: {value:+.2f}%"
            if value is not None
            else f"{name}: undefined"
        )

    print("\nMETRIC STABILITY")

    for method in METHODS:
        metrics = summary[method]

        print(
            f"{method}: "
            f"Precision std={metrics['precision_at_3_std']:.6f}, "
            f"MRR std={metrics['mrr_at_3_std']:.6f}"
        )

    print("\nQUESTION-LEVEL PRECISION COMPARISON")

    for status, question_ids in comparison.items():
        print(f"{status}: {len(question_ids)}")
        print(", ".join(question_ids) or "None")

    print("\nCATEGORY RESULTS")

    for category, records in sorted(category_summary.items()):
        print(f"\n{category}")

        for method in METHODS:
            metrics = records[method]

            print(
                f"  {method}: "
                f"P@3={metrics['precision_at_3']:.4f}, "
                f"MRR@3={metrics['mrr_at_3']:.4f}"
            )

    print("\nRETRIEVAL LATENCY")

    for method in METHODS:
        metrics = summary[method]

        print(
            f"{method}: "
            f"mean={metrics['mean_latency_seconds']:.4f}s, "
            f"median={metrics['median_latency_seconds']:.4f}s"
        )

    print("\nMAXIMUM THEORETICAL IMPROVEMENT")

    for name, value in output[
        "maximum_possible_improvement_percent"
    ].items():
        print(
            f"{name}: {value:.2f}%"
            if value is not None
            else f"{name}: undefined"
        )

    print("\n30% TARGET ASSESSMENT")
    print(f"Precision@3 target met: {precision_target_met}")
    print(f"MRR@3 target met: {mrr_target_met}")

    print(f"\nResults saved to: {OUTPUT_PATH}")
    print("=" * 65)


if __name__ == "__main__":
    main()
