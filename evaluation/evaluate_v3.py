
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALUATION_DIR = ROOT / "evaluation"

RESULTS_PATH = EVALUATION_DIR / "retrieval_results_v3.json"
ANNOTATIONS_PATH = EVALUATION_DIR / "pooled_annotations_v3.local.json"
SPLIT_PATH = EVALUATION_DIR / "dataset_split.json"
OUTPUT_PATH = EVALUATION_DIR / "development_metrics_v3.json"

TOP_K = 3

METHODS = {
    "semantic": "semantic_ids",
    "hybrid_v1": "hybrid_ids",
    "hybrid_v2": "hybrid_v2_ids",
    "hybrid_v3": "hybrid_v3_ids",
}


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def precision_at_k(labels, k=TOP_K):
    return sum(labels[:k]) / k


def reciprocal_rank(labels, k=TOP_K):
    for rank, relevant in enumerate(labels[:k], start=1):
        if relevant:
            return 1 / rank
    return 0.0


def relative_improvement(new, old):
    if old == 0:
        return None
    return (new - old) / old * 100


def main():
    retrieval_results = load_json(RESULTS_PATH)
    annotations = load_json(ANNOTATIONS_PATH)
    dataset_split = load_json(SPLIT_PATH)

    development_ids = {
        question["id"]
        for question in dataset_split["development"]
    }

    relevance_labels = {}

    for question in annotations:
        for candidate in question["candidates"]:
            label = candidate["relevant"]

            if isinstance(label, bool):
                relevance_labels[
                    (question["id"], candidate["chunk_id"])
                ] = label

    per_question_results = []

    for question in retrieval_results:
        question_id = question["id"]

        if question_id not in development_ids:
            continue

        question_result = {
            "id": question_id,
            "category": question["category"],
            "question": question["question"],
        }

        for method, field in METHODS.items():
            chunk_ids = question[field][:TOP_K]

            if len(chunk_ids) != TOP_K:
                raise ValueError(
                    f"Expected {TOP_K} results for "
                    f"{question_id}, {method}"
                )

            labels = []

            for chunk_id in chunk_ids:
                key = (question_id, chunk_id)

                if key not in relevance_labels:
                    raise ValueError(
                        f"Missing annotation: "
                        f"{question_id}, {chunk_id}"
                    )

                labels.append(relevance_labels[key])

            question_result[method] = {
                "precision_at_3": precision_at_k(labels),
                "mrr_at_3": reciprocal_rank(labels),
                "relevant_count": sum(labels),
            }

        per_question_results.append(question_result)

    question_count = len(per_question_results)

    evaluated_ids = [
        result["id"] for result in per_question_results
    ]

    if (
        set(evaluated_ids) != development_ids
        or len(evaluated_ids) != len(development_ids)
    ):
        raise ValueError("Development question mismatch")

    summary = {}

    for method in METHODS:
        summary[method] = {
            "precision_at_3": sum(
                result[method]["precision_at_3"]
                for result in per_question_results
            ) / question_count,

            "mrr_at_3": sum(
                result[method]["mrr_at_3"]
                for result in per_question_results
            ) / question_count,

            "relevant_count": sum(
                result[method]["relevant_count"]
                for result in per_question_results
            ),
        }

    comparison_pairs = {
        "v1_vs_baseline": ("hybrid_v1", "semantic"),
        "v2_vs_baseline": ("hybrid_v2", "semantic"),
        "v3_vs_baseline": ("hybrid_v3", "semantic"),
        "v3_vs_v1": ("hybrid_v3", "hybrid_v1"),
        "v3_vs_v2": ("hybrid_v3", "hybrid_v2"),
    }

    comparisons = {}

    for name, (new, old) in comparison_pairs.items():
        comparisons[name] = {
            metric: relative_improvement(
                summary[new][metric],
                summary[old][metric],
            )
            for metric in ["precision_at_3", "mrr_at_3"]
        }

    output = {
        "subset": "development",
        "question_count": question_count,
        "top_k": TOP_K,
        "summary": summary,
        "relative_improvements_percent": comparisons,
        "per_question_results": per_question_results,
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print("\nDEVELOPMENT EVALUATION — HYBRID V3")
    print("=" * 65)
    print(f"Questions: {question_count}")
    print(f"Retrieval depth: {TOP_K}")

    print("\nOVERALL RESULTS")
    print("-" * 65)

    print(
        f"{'Method':<18}"
        f"{'Precision@3':>14}"
        f"{'MRR@3':>12}"
        f"{'Relevant':>12}"
    )

    for method, metrics in summary.items():
        print(
            f"{method:<18}"
            f"{metrics['precision_at_3']:>14.4f}"
            f"{metrics['mrr_at_3']:>12.4f}"
            f"{metrics['relevant_count']:>12}"
        )

    print("\nRELATIVE IMPROVEMENTS")
    print("-" * 65)

    for name, metrics in comparisons.items():
        print(f"\n{name}")

        for metric, value in metrics.items():
            formatted = (
                f"{value:+.2f}%"
                if value is not None
                else "N/A"
            )
            print(f"  {metric}: {formatted}")

    print("\nPER-QUESTION PRECISION@3")
    print("-" * 65)

    print(
        f"{'Question':<10}"
        f"{'Baseline':>12}"
        f"{'Hybrid V1':>12}"
        f"{'Hybrid V2':>12}"
        f"{'Hybrid V3':>12}"
    )

    for result in per_question_results:
        print(
            f"{result['id']:<10}"
            f"{result['semantic']['precision_at_3']:>12.4f}"
            f"{result['hybrid_v1']['precision_at_3']:>12.4f}"
            f"{result['hybrid_v2']['precision_at_3']:>12.4f}"
            f"{result['hybrid_v3']['precision_at_3']:>12.4f}"
        )

    print(f"\nResults saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
