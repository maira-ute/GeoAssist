
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent

RESULTS_PATH = ROOT / "retrieval_results_v2.json"
ANNOTATIONS_PATH = ROOT / "pooled_annotations_v2.local.json"
SPLIT_PATH = ROOT / "dataset_split.json"
OUTPUT_PATH = ROOT / "development_metrics_v2.json"

TOP_K = 3


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def calculate_metrics(question_id, retrieved_ids, labels):
    relevance = []

    for chunk_id in retrieved_ids[:TOP_K]:
        key = (question_id, chunk_id)

        if key not in labels or labels[key] is None:
            raise ValueError(
                f"Missing annotation: {question_id}, {chunk_id}"
            )

        relevance.append(labels[key])

    precision = sum(relevance) / TOP_K

    reciprocal_rank = 0.0

    for rank, relevant in enumerate(relevance, start=1):
        if relevant:
            reciprocal_rank = 1 / rank
            break

    return {
        "precision_at_3": precision,
        "mrr_at_3": reciprocal_rank
    }


def relative_change(baseline, improved):
    if baseline == 0:
        return None

    return (improved - baseline) / baseline * 100


def main():
    retrieval_results = load_json(RESULTS_PATH)
    annotations = load_json(ANNOTATIONS_PATH)
    dataset_split = load_json(SPLIT_PATH)

    development_ids = {
        question["id"]
        for question in dataset_split["development"]
    }

    labels = {}

    for question in annotations:
        for candidate in question["candidates"]:
            labels[
                (question["id"], candidate["chunk_id"])
            ] = candidate["relevant"]

    methods = {
        "semantic": "semantic_ids",
        "hybrid_v1": "hybrid_ids",
        "hybrid_v2": "hybrid_v2_ids"
    }

    metrics = [
        "precision_at_3",
        "mrr_at_3"
    ]

    summary = {}
    question_results = []

    for question in retrieval_results:
        question_id = question["id"]

        if question_id not in development_ids:
            continue

        result = {
            "id": question_id,
            "question": question["question"],
            "category": question["category"]
        }

        for method, field in methods.items():
            result[method] = calculate_metrics(
                question_id,
                question[field],
                labels
            )

        question_results.append(result)

    evaluated_ids = {
        result["id"]
        for result in question_results
    }

    if evaluated_ids != development_ids:
        raise ValueError(
            "Development questions are missing."
        )

    for method in methods:
        summary[method] = {
            metric: mean(
                result[method][metric]
                for result in question_results
            )
            for metric in metrics
        }

    comparisons = {
        "v1_vs_baseline": {},
        "v2_vs_baseline": {},
        "v2_vs_v1": {}
    }

    for metric in metrics:
        comparisons["v1_vs_baseline"][metric] = (
            relative_change(
                summary["semantic"][metric],
                summary["hybrid_v1"][metric]
            )
        )

        comparisons["v2_vs_baseline"][metric] = (
            relative_change(
                summary["semantic"][metric],
                summary["hybrid_v2"][metric]
            )
        )

        comparisons["v2_vs_v1"][metric] = (
            relative_change(
                summary["hybrid_v1"][metric],
                summary["hybrid_v2"][metric]
            )
        )

    output = {
        "subset": "development",
        "questions_evaluated": len(question_results),
        "top_k": TOP_K,
        "summary": summary,
        "relative_change_percent": comparisons,
        "per_question_results": question_results
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            output,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\nHYBRID V2 DEVELOPMENT EVALUATION")
    print("=" * 65)

    print(f"Questions evaluated: {len(question_results)}")
    print(f"Retrieval depth: {TOP_K}")

    print("\nOVERALL RESULTS")
    print("-" * 65)

    print(
        f"{'Method':<20}"
        f"{'Precision@3':>15}"
        f"{'MRR@3':>15}"
    )

    for method, values in summary.items():
        print(
            f"{method:<20}"
            f"{values['precision_at_3']:>15.4f}"
            f"{values['mrr_at_3']:>15.4f}"
        )

    print("\nRELATIVE IMPROVEMENTS")
    print("-" * 65)

    for comparison, values in comparisons.items():
        print(f"\n{comparison}:")

        for metric, value in values.items():
            if value is None:
                print(f"  {metric}: N/A")
            else:
                print(f"  {metric}: {value:+.2f}%")

    print("\nPER-QUESTION PRECISION@3")
    print("-" * 65)

    print(
        f"{'Question':<12}"
        f"{'Baseline':>12}"
        f"{'Hybrid V1':>12}"
        f"{'Hybrid V2':>12}"
    )

    for result in question_results:
        print(
            f"{result['id']:<12}"
            f"{result['semantic']['precision_at_3']:>12.4f}"
            f"{result['hybrid_v1']['precision_at_3']:>12.4f}"
            f"{result['hybrid_v2']['precision_at_3']:>12.4f}"
        )

    print("\nResults saved to:")
    print(OUTPUT_PATH)

    print("\nHeld-out questions were not evaluated.")


if __name__ == "__main__":
    main()
