
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent

RESULTS_PATH = ROOT / "retrieval_results.json"
ANNOTATIONS_PATH = ROOT / "pooled_annotations.local.json"
SPLIT_PATH = ROOT / "dataset_split.json"
OUTPUT_PATH = ROOT / "development_metrics.json"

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
            labels[(question["id"], candidate["chunk_id"])] = (
                candidate["relevant"]
            )

    methods = {
        "semantic": "semantic_ids",
        "hybrid": "hybrid_ids"
    }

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
        result["id"] for result in question_results
    }

    if evaluated_ids != development_ids:
        raise ValueError("Development questions are missing.")

    for method in methods:
        summary[method] = {
            "precision_at_3": mean(
                result[method]["precision_at_3"]
                for result in question_results
            ),
            "mrr_at_3": mean(
                result[method]["mrr_at_3"]
                for result in question_results
            )
        }

    improvements = {}

    for metric in ["precision_at_3", "mrr_at_3"]:
        improvements[metric] = relative_change(
            summary["semantic"][metric],
            summary["hybrid"][metric]
        )

    output = {
        "subset": "development",
        "questions_evaluated": len(question_results),
        "top_k": TOP_K,
        "summary": summary,
        "relative_change_percent": improvements,
        "per_question_results": question_results
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print("\nDEVELOPMENT RETRIEVAL EVALUATION")
    print("=" * 55)
    print(f"Questions evaluated: {len(question_results)}")
    print(f"Retrieval depth: {TOP_K}")

    print("\nBaseline semantic search")
    print(f"Precision@3: {summary['semantic']['precision_at_3']:.4f}")
    print(f"MRR@3:       {summary['semantic']['mrr_at_3']:.4f}")

    print("\nHybrid search V1")
    print(f"Precision@3: {summary['hybrid']['precision_at_3']:.4f}")
    print(f"MRR@3:       {summary['hybrid']['mrr_at_3']:.4f}")

    print("\nRelative change")

    for metric, change in improvements.items():
        if change is None:
            print(f"{metric}: undefined (zero baseline)")
        else:
            print(f"{metric}: {change:+.2f}%")

    print("\nPER-QUESTION COMPARISON")
    print("-" * 55)

    for result in question_results:
        baseline = result["semantic"]["precision_at_3"]
        hybrid = result["hybrid"]["precision_at_3"]

        if hybrid > baseline:
            status = "IMPROVED"
        elif hybrid < baseline:
            status = "DEGRADED"
        else:
            status = "UNCHANGED"

        print(
            f"{result['id']}: "
            f"{baseline:.3f} -> {hybrid:.3f} | {status}"
        )

    print(f"\nResults saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
