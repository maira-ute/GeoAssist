
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
EVALUATION_DIR = ROOT / "evaluation"

ANNOTATION_PATH = (
    EVALUATION_DIR / "retrieval_depth_annotations_dev.json"
)

RETRIEVAL_PATH = (
    EVALUATION_DIR / "retrieval_depth_dev.local.json"
)

OUTPUT_PATH = (
    EVALUATION_DIR / "retrieval_depth_metrics_dev.json"
)

TOP_K_VALUES = [3, 5, 8]

VALID_LABELS = {
    "supported",
    "partial",
    "not_supported"
}


def load_json(path):

    with open(path, encoding="utf-8") as file:
        return json.load(file)


def main():

    if OUTPUT_PATH.exists():
        raise FileExistsError(
            f"Output already exists: {OUTPUT_PATH}"
        )

    annotations = load_json(ANNOTATION_PATH)
    retrieval = load_json(RETRIEVAL_PATH)

    if annotations["subset"] != "development":
        raise ValueError("Only development annotations allowed.")

    if retrieval["subset"] != "development":
        raise ValueError("Only development retrieval data allowed.")

    records = annotations["results"]
    questions = retrieval["results"]

    annotation_ids = [item["id"] for item in records]
    question_ids = [item["id"] for item in questions]

    if len(records) != 8 or len(questions) != 8:
        raise ValueError("Expected eight development questions.")

    if len(set(annotation_ids)) != len(annotation_ids):
        raise ValueError("Duplicate annotation IDs.")

    if len(set(question_ids)) != len(question_ids):
        raise ValueError("Duplicate retrieval IDs.")

    if set(annotation_ids) != set(question_ids):
        raise ValueError("Question ID mismatch.")

    question_map = {
        item["id"]: item for item in questions
    }

    label_order = {
        "not_supported": 0,
        "partial": 1,
        "supported": 2
    }

    for record in records:

        question = question_map[record["id"]]

        if not question["baseline_top_3_match"]:
            raise ValueError("Baseline ranking mismatch.")

        if len(question["expected_elements"]) != 4:
            raise ValueError("Expected four answer elements.")

        source_ids = [
            source["chunk_id"]
            for source in question["sources"]
        ]

        if len(source_ids) != 8 or len(set(source_ids)) != 8:
            raise ValueError("Expected eight unique sources.")

        for top_k in TOP_K_VALUES:

            key = f"top_{top_k}"
            labels = record[key]

            if question["configurations"][key] != source_ids[:top_k]:
                raise ValueError("Retrieval configuration mismatch.")

            if len(labels) != 4:
                raise ValueError(
                    f"Incorrect element count: {record['id']}"
                )

            if not set(labels).issubset(VALID_LABELS):
                raise ValueError(
                    f"Invalid labels: {record['id']}"
                )

        for element in range(4):

            scores = [
                label_order[record[f"top_{k}"][element]]
                for k in TOP_K_VALUES
            ]

            if scores != sorted(scores):
                raise ValueError(
                    f"Unexpected evidence downgrade: {record['id']}"
                )

    print("Annotation validation passed.")

    metrics = {}

    for top_k in TOP_K_VALUES:

        key = f"top_{top_k}"

        labels = [
            label
            for record in records
            for label in record[key]
        ]

        counts = Counter(labels)
        total = len(labels)

        fully_supported_questions = sum(
            all(label == "supported" for label in record[key])
            for record in records
        )

        metrics[key] = {
            "top_k": top_k,
            "question_count": len(records),
            "chunk_occurrences": len(records) * top_k,
            "expected_elements": total,
            "fully_supported": counts["supported"],
            "partially_supported": counts["partial"],
            "not_supported": counts["not_supported"],
            "evidence_coverage": counts["supported"] / total,
            "fully_supported_questions": fully_supported_questions
        }

    baseline = metrics["top_3"]["evidence_coverage"]

    for key, result in metrics.items():

        coverage = result["evidence_coverage"]

        result["relative_improvement_percent"] = (
            (coverage - baseline) / baseline * 100
            if baseline > 0 else None
        )

        result["absolute_improvement_pp"] = (
            coverage - baseline
        ) * 100

    print("\n" + "=" * 65)
    print("GEOASSIST - RETRIEVAL DEPTH EVALUATION")
    print("=" * 65)

    for key, result in metrics.items():

        print(f"\nTOP-{result['top_k']}")
        print("-" * 65)

        print(
            f"Chunk occurrences: "
            f"{result['chunk_occurrences']}"
        )

        print(
            f"Fully supported elements: "
            f"{result['fully_supported']}"
        )

        print(
            f"Partially supported elements: "
            f"{result['partially_supported']}"
        )

        print(
            f"Not supported elements: "
            f"{result['not_supported']}"
        )

        print(
            f"Evidence coverage: "
            f"{result['evidence_coverage'] * 100:.2f}%"
        )

        print(
            f"Relative improvement: "
            f"{result['relative_improvement_percent']:.2f}%"
        )

        print(
            f"Absolute improvement: "
            f"{result['absolute_improvement_pp']:.2f} pp"
        )

        print(
            f"Fully supported questions: "
            f"{result['fully_supported_questions']}/8"
        )

    print("\nPER-QUESTION EVIDENCE COVERAGE")
    print("-" * 65)

    per_question = []

    for record in records:

        result = {"id": record["id"]}

        for top_k in TOP_K_VALUES:

            key = f"top_{top_k}"

            result[key] = (
                record[key].count("supported") / 4
            )

        per_question.append(result)

        print(
            f"{record['id']}: "
            f"Top-3={result['top_3'] * 100:.0f}% | "
            f"Top-5={result['top_5'] * 100:.0f}% | "
            f"Top-8={result['top_8'] * 100:.0f}%"
        )

    output = {
        "experiment": "retrieval_depth_optimization",
        "subset": "development",
        "annotation_method": annotations["annotation_method"],
        "researcher_verified": annotations["researcher_verified"],
        "metric_type": "diagnostic",
        "metrics": metrics,
        "per_question_results": per_question,
        "heldout_questions_processed": 0
    }

    temporary_path = OUTPUT_PATH.with_suffix(".tmp")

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

    temporary_path.replace(OUTPUT_PATH)

    print("\n" + "=" * 65)
    print("RETRIEVAL DEPTH EVALUATION COMPLETE")
    print("=" * 65)

    print("Held-out questions processed: 0")
    print(f"Results saved to: {OUTPUT_PATH}")

    print(
        "\nNOTE: Evidence coverage is a diagnostic metric, "
        "not a measurement of generated answer quality."
    )

    print(
        "WARNING: Evidence annotations are AI-assisted "
        "and not fully researcher-verified."
    )


if __name__ == "__main__":
    main()
