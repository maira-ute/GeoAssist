
import json
import statistics
from pathlib import Path
from collections import defaultdict


FOLDER = Path(__file__).resolve().parent

RESULTS_PATH = (
    FOLDER / "enrichment_retrieval_results.json"
)

ANNOTATIONS_PATH = (
    FOLDER / "enrichment_annotations_revised.json"
)

CANDIDATES_PATH = (
    FOLDER / "enrichment_candidates.local.json"
)

OUTPUT_PATH = (
    FOLDER / "enrichment_metrics_revised.json"
)

PIPELINES = ["baseline", "enhanced_e"]


def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


results = load_json(RESULTS_PATH)
annotations = load_json(ANNOTATIONS_PATH)
candidates = load_json(CANDIDATES_PATH)

TOP_K = results["top_k"]
RUNS = results["runs"]
QUESTION_COUNT = results["question_count"]


print("=" * 65)
print("KNOWLEDGE ENRICHMENT EVALUATION")
print("=" * 65)


# Step 1: Validate relevance annotations.

labels = {}

for item in annotations:

    question_id = item["id"]

    for candidate in item["candidates"]:

        key = (
            question_id,
            candidate["chunk_id"]
        )

        if key in labels:
            raise ValueError(
                f"Duplicate annotation: {key}"
            )

        relevant = candidate["relevant"]

        if type(relevant) is not bool:
            raise ValueError(
                f"Invalid relevance label: {key}"
            )

        labels[key] = relevant


expected_pairs = {
    (item["id"], candidate["chunk_id"])
    for item in candidates
    for candidate in item["candidates"]
}

missing = expected_pairs - set(labels)
extra = set(labels) - expected_pairs

if missing or extra:

    raise ValueError(
        f"Missing annotations: {missing}\n"
        f"Unexpected annotations: {extra}"
    )

if len(labels) != results[
    "unique_question_passage_pairs"
]:
    raise ValueError(
        "Annotation count does not match benchmark"
    )

print(f"\nValidated annotations: {len(labels)}")
print(f"Relevant pairs: {sum(labels.values())}")

print(
    f"Irrelevant pairs: "
    f"{len(labels) - sum(labels.values())}"
)

print("Annotation validation: PASSED")


# Step 2: Define retrieval metrics.

def calculate_metrics(records):

    total_relevant = sum(
        record["relevant_count"]
        for record in records
    )

    total_retrieved = len(records) * TOP_K

    return {
        "precision_at_3": (
            total_relevant / total_retrieved
        ),
        "mrr_at_3": statistics.mean(
            record["reciprocal_rank"]
            for record in records
        ),
        "evidence_availability": statistics.mean(
            record["has_evidence"]
            for record in records
        ),
        "relevant_passages": total_relevant,
        "retrieved_passages": total_retrieved,
        "query_count": len(records)
    }


def relative_change(baseline, enhanced):

    if baseline == 0:
        return None

    return (
        (enhanced - baseline) / baseline * 100
    )


# Step 3: Score every retrieval operation.

scored = {
    pipeline: []
    for pipeline in PIPELINES
}

retrieved_pairs = set()
seen_runs = set()

expected_questions = {
    item["id"]
    for item in candidates
}

for run in results["run_results"]:

    run_number = run["run"]

    if run_number in seen_runs:
        raise ValueError("Duplicate run number")

    seen_runs.add(run_number)

    run_questions = [
        item["id"]
        for item in run["results"]
    ]

    if (
        len(run_questions) != QUESTION_COUNT
        or set(run_questions) != expected_questions
    ):
        raise ValueError(
            f"Invalid question coverage in run "
            f"{run_number}"
        )

    for item in run["results"]:

        question_id = item["id"]

        for pipeline in PIPELINES:

            chunk_ids = item[pipeline]["chunk_ids"]

            if (
                len(chunk_ids) != TOP_K
                or len(set(chunk_ids)) != TOP_K
            ):
                raise ValueError(
                    f"Invalid ranking: {question_id}"
                )

            relevance = []

            for chunk_id in chunk_ids:

                key = (question_id, chunk_id)

                retrieved_pairs.add(key)

                relevance.append(labels[key])

            first_relevant_rank = next(
                (
                    rank
                    for rank, relevant
                    in enumerate(relevance, start=1)
                    if relevant
                ),
                None
            )

            reciprocal_rank = (
                1 / first_relevant_rank
                if first_relevant_rank
                else 0.0
            )

            scored[pipeline].append({
                "id": question_id,
                "category": item["category"],
                "run": run_number,
                "relevance": relevance,
                "relevant_count": sum(relevance),
                "precision_at_3": (
                    sum(relevance) / TOP_K
                ),
                "reciprocal_rank": reciprocal_rank,
                "has_evidence": int(any(relevance))
            })


if seen_runs != set(range(1, RUNS + 1)):
    raise ValueError("Unexpected run coverage")

if retrieved_pairs != expected_pairs:
    raise ValueError(
        "Retrieved pairs do not match annotation pool"
    )


# Step 4: Calculate overall metrics.

overall = {}

for pipeline in PIPELINES:

    overall[pipeline] = calculate_metrics(
        scored[pipeline]
    )


# Step 5: Calculate metrics for individual runs.

per_run = {}

for pipeline in PIPELINES:

    per_run[pipeline] = []

    for run_number in range(1, RUNS + 1):

        records = [
            record
            for record in scored[pipeline]
            if record["run"] == run_number
        ]

        metrics = calculate_metrics(records)

        metrics["run"] = run_number

        per_run[pipeline].append(metrics)


# Step 6: Measure metric fluctuations.

metric_names = [
    "precision_at_3",
    "mrr_at_3",
    "evidence_availability"
]

stability = {}

for pipeline in PIPELINES:

    stability[pipeline] = {}

    for metric in metric_names:

        values = [
            item[metric]
            for item in per_run[pipeline]
        ]

        stability[pipeline][metric] = {
            "mean": statistics.mean(values),
            "standard_deviation": (
                statistics.stdev(values)
                if len(values) > 1
                else 0.0
            ),
            "minimum": min(values),
            "maximum": max(values)
        }


# Step 7: Compare overall metrics.

comparison = {}

for metric in metric_names:

    baseline = overall["baseline"][metric]
    enhanced = overall["enhanced_e"][metric]

    improvement = relative_change(
        baseline,
        enhanced
    )

    comparison[metric] = {
        "baseline": baseline,
        "enhanced_e": enhanced,
        "absolute_change_percentage_points": (
            (enhanced - baseline) * 100
        ),
        "relative_change_percent": improvement,
        "target_30_percent_reached": (
            improvement is not None
            and improvement >= 30
        ),
        "maximum_possible_relative_improvement": (
            relative_change(baseline, 1.0)
        )
    }


# Step 8: Calculate category-level metrics.

categories = sorted({
    item["category"]
    for item in candidates
})

category_results = {}

for category in categories:

    category_results[category] = {}

    for pipeline in PIPELINES:

        records = [
            record
            for record in scored[pipeline]
            if record["category"] == category
        ]

        category_results[category][pipeline] = (
            calculate_metrics(records)
        )


# Step 9: Compare individual questions.

question_results = []

outcomes = {
    "improved": 0,
    "unchanged": 0,
    "degraded": 0
}

for item in candidates:

    question_id = item["id"]

    baseline = statistics.mean(
        record["precision_at_3"]
        for record in scored["baseline"]
        if record["id"] == question_id
    )

    enhanced = statistics.mean(
        record["precision_at_3"]
        for record in scored["enhanced_e"]
        if record["id"] == question_id
    )

    if enhanced > baseline + 1e-9:
        outcome = "improved"

    elif enhanced < baseline - 1e-9:
        outcome = "degraded"

    else:
        outcome = "unchanged"

    outcomes[outcome] += 1

    question_results.append({
        "id": question_id,
        "category": item["category"],
        "question": item["question"],
        "baseline_precision_at_3": baseline,
        "enhanced_e_precision_at_3": enhanced,
        "outcome": outcome
    })


# Step 10: Evaluate source relevance.

source_lookup = {
    (item["id"], candidate["chunk_id"]):
    candidate["source_group"]
    for item in candidates
    for candidate in item["candidates"]
}

source_results = {}

for pipeline in PIPELINES:

    counts = defaultdict(
        lambda: {
            "retrieved": 0,
            "relevant": 0
        }
    )

    for run in results["run_results"]:

        for item in run["results"]:

            for chunk_id in (
                item[pipeline]["chunk_ids"]
            ):

                key = (item["id"], chunk_id)

                source = source_lookup[key]

                counts[source]["retrieved"] += 1

                counts[source]["relevant"] += int(
                    labels[key]
                )

    for source, values in counts.items():

        values["relevance_rate"] = (
            values["relevant"]
            / values["retrieved"]
        )

    source_results[pipeline] = dict(counts)


# Step 11: Save evaluation results.

output = {
    "experiment": "knowledge_base_enrichment",
    "annotation_method": "AI-assisted partially audited",
    "researcher_verified": False,
    "question_count": QUESTION_COUNT,
    "runs": RUNS,
    "top_k": TOP_K,
    "unique_annotations": len(labels),
    "overall": overall,
    "comparison": comparison,
    "per_run": per_run,
    "metric_stability": stability,
    "category_results": category_results,
    "question_outcomes": outcomes,
    "question_results": question_results,
    "source_results": source_results,
    "retrieval_performance": results["summary"]
}

temporary_path = OUTPUT_PATH.with_suffix(".tmp")

temporary_path.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

temporary_path.replace(OUTPUT_PATH)


# Step 12: Print evaluation summary.

print("\n" + "=" * 65)
print("OVERALL RESULTS")
print("=" * 65)

for metric, values in comparison.items():

    print(f"\n{metric.upper()}")

    print(
        f"  Baseline: "
        f"{values['baseline'] * 100:.2f}%"
    )

    print(
        f"  Enhanced E: "
        f"{values['enhanced_e'] * 100:.2f}%"
    )

    print(
        f"  Absolute change: "
        f"{values['absolute_change_percentage_points']:+.2f} pp"
    )

    change = values["relative_change_percent"]

    if change is not None:

        print(
            f"  Relative improvement: "
            f"{change:+.2f}%"
        )

    else:

        print(
            "  Relative improvement: "
            "undefined (zero baseline)"
        )

    print(
        f"  Numerical 30% target reached: "
        f"{values['target_30_percent_reached']}"
    )


print("\n" + "=" * 65)
print("CATEGORY RESULTS — PRECISION@3")
print("=" * 65)

for category, values in category_results.items():

    baseline = (
        values["baseline"]["precision_at_3"]
        * 100
    )

    enhanced = (
        values["enhanced_e"]["precision_at_3"]
        * 100
    )

    print(
        f"{category}: "
        f"{baseline:.2f}% -> {enhanced:.2f}%"
    )


print("\nQUESTION OUTCOMES")

for outcome, count in outcomes.items():

    print(f"  {outcome}: {count}")


print("\nSOURCE RELEVANCE")

for pipeline, sources in source_results.items():

    print(f"\n{pipeline.upper()}")

    for source, values in sources.items():

        print(
            f"  {source}: "
            f"{values['relevant']}/"
            f"{values['retrieved']} relevant "
            f"({values['relevance_rate'] * 100:.2f}%)"
        )


print("\nMETRIC STABILITY")

for pipeline, metrics in stability.items():

    print(f"\n{pipeline.upper()}")

    for metric, values in metrics.items():

        print(
            f"  {metric}: "
            f"SD = "
            f"{values['standard_deviation'] * 100:.4f} pp"
        )


print(f"\nResults saved to: {OUTPUT_PATH}")

print(
    "\nIMPORTANT: Metrics are based on "
    "unverified AI-assisted annotations."
)

print("\nENRICHMENT EVALUATION COMPLETED")
