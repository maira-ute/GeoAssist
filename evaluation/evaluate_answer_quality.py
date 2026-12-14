
import json
import argparse
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
EVALUATION_DIR = ROOT / "evaluation"

RUNS = 3
TARGET_IMPROVEMENT = 30.0


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def validate_annotations(annotations, answers, context):

    if not answers["completed"]:
        raise ValueError("Generation experiment is incomplete.")

    if annotations["subset"] != answers["subset"]:
        raise ValueError("Dataset subset mismatch.")

    if context["subset"] != answers["subset"]:
        raise ValueError("Context subset mismatch.")

    if annotations["pipeline"] != answers["pipeline"]:
        raise ValueError("Pipeline mismatch.")

    questions = {
        item["id"]: item
        for item in context["results"]
    }

    expected_keys = {
        (question_id, run)
        for question_id in questions
        for run in range(1, RUNS + 1)
    }

    answer_map = {
        (item["id"], item["run"]): item
        for item in answers["results"]
    }

    annotation_map = {
        (item["id"], item["run"]): item
        for item in annotations["results"]
    }

    if len(answer_map) != len(answers["results"]):
        raise ValueError("Duplicate generated answers.")

    if len(annotation_map) != len(annotations["results"]):
        raise ValueError("Duplicate annotations.")

    if set(answer_map) != expected_keys:
        raise ValueError("Missing or unexpected answers.")

    if set(annotation_map) != expected_keys:
        raise ValueError("Missing or unexpected annotations.")

    for key, annotation in annotation_map.items():

        question_id, run = key

        question = questions[question_id]
        answer = answer_map[key]

        elements = annotation["expected_elements_covered"]

        if len(elements) != len(question["expected_elements"]):
            raise ValueError(
                f"Incorrect expected element count: {key}"
            )

        if any(type(value) is not bool for value in elements):
            raise ValueError(
                f"Invalid expected element label: {key}"
            )

        expected_source_ids = [
            source["chunk_id"]
            for source in question["sources"]
        ]

        expected_depth = 8 if answers["pipeline"] in ("enhanced_c", "enhanced_d") else 3
        if len(expected_source_ids) != expected_depth or len(set(expected_source_ids)) != expected_depth:
            raise ValueError(f"Invalid source count: {key}")
        if [source["source_number"] for source in question["sources"]] != list(range(1, expected_depth + 1)):
            raise ValueError(f"Invalid source numbering: {key}")

        if answer["source_chunk_ids"] != expected_source_ids:
            raise ValueError(
                f"Fixed context mismatch: {key}"
            )

        valid_sources = {
            source["source_number"]
            for source in question["sources"]
        }

        for claim in annotation["claims"]:

            if not claim["claim"].strip():
                raise ValueError(f"Empty claim: {key}")

            if type(claim["supported"]) is not bool:
                raise ValueError(
                    f"Invalid support label: {key}"
                )

            cited = claim["cited_sources"]
            supported = claim["supported_cited_sources"]

            if len(cited) != len(set(cited)):
                raise ValueError(
                    f"Duplicate citation: {key}"
                )

            if len(supported) != len(set(supported)):
                raise ValueError(
                    f"Duplicate supported citation: {key}"
                )

            if not set(supported).issubset(cited):
                raise ValueError(
                    f"Supported citation not cited: {key}"
                )

            if not set(supported).issubset(valid_sources):
                raise ValueError(
                    f"Invalid supported source: {key}"
                )

            if supported and not claim["supported"]:
                raise ValueError(
                    f"Inconsistent grounding label: {key}"
                )

    print("Annotation validation passed.")

    return answer_map


def ratio(numerator, denominator):

    if denominator == 0:
        return None

    return numerator / denominator


def calculate_metrics(records, answer_map):

    total_elements = 0
    covered_elements = 0

    total_claims = 0
    cited_claims = 0
    unsupported_claims = 0

    total_associations = 0
    supported_associations = 0

    no_claim_answers = 0
    uncited_factual_answers = 0

    latencies = []
    word_counts = []
    compliant_answers = 0

    for record in records:

        key = (record["id"], record["run"])
        answer = answer_map[key]

        elements = record["expected_elements_covered"]
        claims = record["claims"]

        total_elements += len(elements)
        covered_elements += sum(elements)

        total_claims += len(claims)

        if not claims:
            no_claim_answers += 1

        if claims and not any(
            claim["cited_sources"]
            for claim in claims
        ):
            uncited_factual_answers += 1

        for claim in claims:

            if claim["cited_sources"]:
                cited_claims += 1

            if not claim["supported"]:
                unsupported_claims += 1

            total_associations += len(
                claim["cited_sources"]
            )

            supported_associations += len(
                claim["supported_cited_sources"]
            )

        latencies.append(
            answer["generation_latency_seconds"]
        )

        word_counts.append(answer["word_count"])

        compliant_answers += int(
            answer["within_word_limit"]
        )

    # Completely uncited factual answers receive
    # one zero-credit unit in citation correctness.
    adjusted_associations = (
        total_associations + uncited_factual_answers
    )

    return {
        "answer_count": len(records),
        "answer_completeness": ratio(
            covered_elements,
            total_elements
        ),
        "citation_correctness": ratio(
            supported_associations,
            adjusted_associations
        ),
        "citation_coverage": ratio(
            cited_claims,
            total_claims
        ),
        "unsupported_claim_rate": ratio(
            unsupported_claims,
            total_claims
        ),
        "mean_generation_latency_seconds": mean(
            latencies
        ),
        "mean_word_count": mean(word_counts),
        "word_limit_compliance": ratio(
            compliant_answers,
            len(records)
        ),
        "counts": {
            "expected_elements": total_elements,
            "covered_elements": covered_elements,
            "factual_claims": total_claims,
            "cited_claims": cited_claims,
            "unsupported_claims": unsupported_claims,
            "citation_associations": total_associations,
            "supported_citation_associations":
                supported_associations,
            "adjusted_citation_denominator":
                adjusted_associations,
            "no_claim_answers": no_claim_answers,
            "uncited_factual_answers":
                uncited_factual_answers,
            "word_limit_compliant_answers":
                compliant_answers
        }
    }


def calculate_variability(run_metrics):

    metric_names = [
        "answer_completeness",
        "citation_correctness",
        "citation_coverage",
        "unsupported_claim_rate",
        "mean_generation_latency_seconds"
    ]

    variability = {}

    for name in metric_names:

        values = [
            run[name]
            for run in run_metrics.values()
            if run[name] is not None
        ]

        if not values:
            continue

        variability[name] = {
            "mean": mean(values),
            "standard_deviation": (
                stdev(values) if len(values) > 1 else None
            ),
            "minimum": min(values),
            "maximum": max(values),
            "range": max(values) - min(values)
        }

    return variability


def calculate_targets(metrics):

    targets = {}

    for name in [
        "answer_completeness",
        "citation_correctness"
    ]:

        baseline = metrics[name]

        if baseline is None or baseline == 0:
            targets[name] = {
                "baseline": baseline,
                "relative_target_defined": False
            }
            continue

        required = baseline * (
            1 + TARGET_IMPROVEMENT / 100
        )

        maximum_improvement = (
            (1 - baseline) / baseline
        ) * 100

        targets[name] = {
            "baseline": baseline,
            "relative_target_defined": True,
            "required_score": required,
            "target_relative_improvement_percent":
                TARGET_IMPROVEMENT,
            "maximum_possible_improvement_percent":
                maximum_improvement,
            "mathematically_feasible": required <= 1
        }

    return targets


def print_metrics(metrics):

    names = {
        "answer_completeness": "Answer completeness",
        "citation_correctness": "Citation correctness",
        "citation_coverage": "Citation coverage",
        "unsupported_claim_rate": "Unsupported claim rate",
        "word_limit_compliance": "Word limit compliance"
    }

    for key, label in names.items():

        value = metrics[key]

        formatted = (
            f"{value * 100:.2f}%"
            if value is not None
            else "N/A"
        )

        print(f"{label}: {formatted}")

    print(
        "Mean generation latency: "
        f"{metrics['mean_generation_latency_seconds']:.2f} s"
    )

    print(
        f"Mean word count: "
        f"{metrics['mean_word_count']:.2f}"
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--pipeline",
        default="baseline"
    )

    parser.add_argument(
        "--subset",
        choices=["dev", "heldout"],
        default="dev"
    )

    parser.add_argument(
        "--reviewed",
        action="store_true",
        help="Evaluate researcher-reviewed annotations separately."
    )

    parser.add_argument(
        "--batch", action="store_true",
        help="Evaluate batch-audited annotations separately."
    )
    args = parser.parse_args()
    if args.reviewed and args.batch:
        parser.error("--reviewed and --batch cannot be used together.")

    pipeline = args.pipeline
    subset = args.subset

    review_suffix = "_batch" if args.batch else ("_reviewed" if args.reviewed else "")

    annotation_path = EVALUATION_DIR / (
        f"{pipeline}_answer_annotations{review_suffix}_{subset}.json"
    )

    answer_path = EVALUATION_DIR / (
        f"{pipeline}_answers_{subset}.local.json"
    )

    if pipeline in ("enhanced_c", "enhanced_d"):
        context_path = EVALUATION_DIR / f"retrieval_depth_{subset}.local.json"
    else:
        context_path = EVALUATION_DIR / f"answer_quality_context_{subset}.local.json"

    output_path = EVALUATION_DIR / (
        f"{pipeline}_answer_metrics{review_suffix}_{subset}.json"
    )

    if output_path.exists():
        raise FileExistsError(
            f"Metrics file already exists: {output_path}"
        )

    annotations = load_json(annotation_path)
    if args.reviewed:
        if annotations.get("researcher_verified") is not True:
            raise ValueError("Researcher review is incomplete.")
        if not all(item.get("reviewed") is True for item in annotations["results"]):
            raise ValueError("Not all answers have been reviewed.")

    answers = load_json(answer_path)
    context = load_json(context_path)

    answer_map = validate_annotations(
        annotations,
        answers,
        context
    )

    records = annotations["results"]

    overall = calculate_metrics(records, answer_map)

    run_metrics = {}

    for run in range(1, RUNS + 1):

        run_records = [
            record
            for record in records
            if record["run"] == run
        ]

        run_metrics[f"run_{run}"] = calculate_metrics(
            run_records,
            answer_map
        )

    question_metrics = {}

    question_ids = sorted({
        record["id"]
        for record in records
    })

    for question_id in question_ids:

        question_records = [
            record
            for record in records
            if record["id"] == question_id
        ]

        question_metrics[question_id] = calculate_metrics(
            question_records,
            answer_map
        )

    variability = calculate_variability(run_metrics)

    output = {
        "pipeline": pipeline,
        "annotation_file": annotation_path.name,
        "reviewed_mode": args.reviewed,
        "batch_mode": args.batch,
        "subset": annotations["subset"],
        "annotation_method":
            annotations["annotation_method"],
        "researcher_verified":
            annotations["researcher_verified"],
        "aggregation_method":
            "Micro-averaged claim and element counts",
        "overall_metrics": overall,
        "per_run_metrics": run_metrics,
        "per_question_metrics": question_metrics,
        "variability": variability
    }

    if pipeline == "baseline":
        output["improvement_targets"] = (
            calculate_targets(overall)
        )

    print("\n" + "=" * 65)
    print("GEOASSIST - ANSWER QUALITY EVALUATION")
    print("=" * 65)

    print(f"Pipeline: {pipeline}")
    print(f"Subset: {annotations['subset']}")
    print(f"Evaluated answers: {len(records)}")
    print(
        "Researcher verified: "
        f"{annotations['researcher_verified']}"
    )

    print("\nOVERALL METRICS")
    print("-" * 65)

    print_metrics(overall)

    print("\nEVALUATION COUNTS")
    print("-" * 65)

    for name, value in overall["counts"].items():
        print(f"{name}: {value}")

    print("\nRESULTS BY RUN")
    print("-" * 65)

    for run_name, metrics in run_metrics.items():
        print(f"\n{run_name.upper()}")
        print_metrics(metrics)

    print("\nQUALITY VARIABILITY")
    print("-" * 65)

    for name in [
        "answer_completeness",
        "citation_correctness",
        "citation_coverage",
        "unsupported_claim_rate"
    ]:

        if name not in variability:
            continue

        values = variability[name]
        sd = values["standard_deviation"]

        print(f"\n{name}")

        print(
            f"  Minimum: {values['minimum'] * 100:.2f}%"
        )

        print(
            f"  Maximum: {values['maximum'] * 100:.2f}%"
        )

        if sd is not None:
            print(
                f"  Standard deviation: "
                f"{sd * 100:.2f} percentage points"
            )

    if pipeline == "baseline":

        print("\n30% RELATIVE IMPROVEMENT TARGETS")
        print("-" * 65)

        for name, target in output[
            "improvement_targets"
        ].items():

            print(f"\n{name}")

            if not target["relative_target_defined"]:
                print("Relative improvement undefined.")
                continue

            print(
                f"  Baseline: "
                f"{target['baseline'] * 100:.2f}%"
            )

            print(
                f"  Required score: "
                f"{target['required_score'] * 100:.2f}%"
            )

            print(
                f"  Maximum possible improvement: "
                f"{target['maximum_possible_improvement_percent']:.2f}%"
            )

            print(
                "  Mathematically feasible: "
                f"{target['mathematically_feasible']}"
            )

    temporary_path = output_path.with_suffix(".tmp")

    with open(
        temporary_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_path.replace(output_path)

    print("\n" + "=" * 65)
    print("ANSWER QUALITY EVALUATION COMPLETE")
    print("=" * 65)

    print(f"Results saved to: {output_path}")

    if annotations["researcher_verified"]:
        print("\nNOTE: Researcher-reviewed AI-assisted annotations; "
              "not an independent blinded assessment.")

    if not annotations["researcher_verified"]:
        print(
            "\nWARNING: AI-assisted annotations have "
            "not been researcher-reviewed."
        )


if __name__ == "__main__":
    main()
