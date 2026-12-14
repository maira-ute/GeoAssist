import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from enhanced_rag_pipeline import EnhancedRAGPipeline
from llm_client import LLMClient


EVALUATION_DIR = ROOT / "evaluation"

CONTEXT_PATH = (
    EVALUATION_DIR /
    "answer_quality_context_dev.local.json"
)

OUTPUT_A = (
    EVALUATION_DIR /
    "enhanced_a_answers_dev.local.json"
)

OUTPUT_B = (
    EVALUATION_DIR /
    "enhanced_b_answers_dev.local.json"
)

RUNS = 3
EXPECTED_QUESTIONS = 8
WORD_LIMIT = 120


def save_json(path, data):

    temporary_path = path.with_suffix(".tmp")

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_path.replace(path)


def create_output(pipeline_name, stages):

    return {
        "experiment": "answer_quality_optimization",
        "pipeline": pipeline_name,
        "subset": "development",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "configuration": {
            "model": "llama3.2:3b",
            "temperature": 0.2,
            "num_predict": 256,
            "requested_word_limit": WORD_LIMIT,
            "retrieval_method": "semantic",
            "top_k": 3,
            "runs": RUNS,
            "seed": None,
            "fixed_context": True,
            "warmup": True,
            "stages": stages,
            "llm_calls_per_answer": len(stages)
        },
        "question_count": EXPECTED_QUESTIONS,
        "expected_answer_count": (
            EXPECTED_QUESTIONS * RUNS
        ),
        "completed": False,
        "results": []
    }


def validate_context(dataset):

    if dataset["subset"] != "development":
        raise ValueError(
            "Only development questions are allowed."
        )

    questions = dataset["results"]

    if len(questions) != EXPECTED_QUESTIONS:
        raise ValueError(
            "Unexpected number of questions."
        )

    ids = [item["id"] for item in questions]

    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate question IDs.")

    for item in questions:

        if item["subset"] != "development":
            raise ValueError(
                "Non-development question detected."
            )

        sources = item["sources"]

        if len(sources) != 3:
            raise ValueError(
                f"{item['id']}: expected three sources."
            )

        chunk_ids = [
            source["chunk_id"]
            for source in sources
        ]

        if len(set(chunk_ids)) != 3:
            raise ValueError(
                f"{item['id']}: duplicate sources."
            )

        numbers = [
            source["source_number"]
            for source in sources
        ]

        if numbers != [1, 2, 3]:
            raise ValueError(
                f"{item['id']}: incorrect source order."
            )

    return questions


def build_record(item, run, answer, latency):

    word_count = len(answer.split())

    source_references = []

    for source in item["sources"]:

        metadata = source["metadata"]

        source_references.append(
            f"[Source {source['source_number']}] "
            f"{metadata['title']} - "
            f"{metadata['author']}, "
            f"PDF page {metadata['page_number']}"
        )

    return {
        "id": item["id"],
        "run": run,
        "category": item["category"],
        "question": item["question"],
        "answer": answer,
        "sources": source_references,
        "source_chunk_ids": [
            source["chunk_id"]
            for source in item["sources"]
        ],
        "generation_latency_seconds": round(
            latency, 4
        ),
        "word_count": word_count,
        "within_word_limit": (
            word_count <= WORD_LIMIT
        )
    }


def summarize(results):

    latencies = [
        result["generation_latency_seconds"]
        for result in results
    ]

    word_counts = [
        result["word_count"]
        for result in results
    ]

    compliant = sum(
        result["within_word_limit"]
        for result in results
    )

    return {
        "answer_count": len(results),
        "mean_generation_latency_seconds": round(
            mean(latencies), 4
        ),
        "median_generation_latency_seconds": round(
            median(latencies), 4
        ),
        "total_generation_latency_seconds": round(
            sum(latencies), 4
        ),
        "mean_word_count": round(
            mean(word_counts), 4
        ),
        "within_word_limit_count": compliant,
        "word_limit_compliance_percent": round(
            compliant / len(results) * 100, 4
        )
    }


def print_summary(name, output):

    summary = output["summary"]

    print("\n" + "=" * 65)
    print(name)
    print("=" * 65)

    print(
        f"Answers generated: "
        f"{summary['answer_count']}"
    )

    print(
        f"Average latency: "
        f"{summary['mean_generation_latency_seconds']:.2f} s"
    )

    print(
        f"Median latency: "
        f"{summary['median_generation_latency_seconds']:.2f} s"
    )

    print(
        f"Average word count: "
        f"{summary['mean_word_count']:.2f}"
    )

    print(
        f"Word limit compliance: "
        f"{summary['word_limit_compliance_percent']:.2f}%"
    )


def main():

    if OUTPUT_A.exists() or OUTPUT_B.exists():
        raise FileExistsError(
            "Output files already exist. "
            "Existing experimental results will not "
            "be overwritten."
        )

    with open(CONTEXT_PATH, encoding="utf-8") as file:
        dataset = json.load(file)

    questions = validate_context(dataset)

    output_a = create_output(
        "enhanced_a",
        [
            "evidence_extraction_v2",
            "structured_generation_v2"
        ]
    )

    output_b = create_output(
        "enhanced_b",
        [
            "evidence_extraction_v2",
            "structured_generation_v2",
            "answer_verification_v2"
        ]
    )

    pipeline = EnhancedRAGPipeline()

    print("Warming up the language model...")

    llm = LLMClient()
    llm.generate("Reply with the word READY.")

    total = len(questions) * RUNS
    completed = 0

    for run in range(1, RUNS + 1):

        print("\n" + "#" * 65)
        print(f"RUN {run}/{RUNS}")
        print("#" * 65)

        for item in questions:

            print("\n" + "=" * 65)
            print(
                f"Question: {item['id']} | "
                f"Run: {run}"
            )
            print(item["question"])
            print("=" * 65)

            result = pipeline.answer(
                question=item["question"],
                sources=item["sources"]
            )

            stage_latencies = result["stage_latencies"]

            latency_a = (
                stage_latencies["evidence_extraction"]
                + stage_latencies["structured_generation"]
            )

            latency_b = result[
                "generation_latency_seconds"
            ]

            record_a = build_record(
                item=item,
                run=run,
                answer=result["draft_answer"],
                latency=latency_a
            )

            record_b = build_record(
                item=item,
                run=run,
                answer=result["answer"],
                latency=latency_b
            )

            record_a["extracted_evidence"] = (
                result["extracted_evidence"]
            )

            record_b["extracted_evidence"] = (
                result["extracted_evidence"]
            )

            record_b["draft_answer"] = (
                result["draft_answer"]
            )

            record_a["stage_latencies"] = {
                "evidence_extraction": (
                    stage_latencies["evidence_extraction"]
                ),
                "structured_generation": (
                    stage_latencies["structured_generation"]
                )
            }

            record_b["stage_latencies"] = (
                stage_latencies
            )

            output_a["results"].append(record_a)
            output_b["results"].append(record_b)

            # Save progress after every question.
            save_json(OUTPUT_A, output_a)
            save_json(OUTPUT_B, output_b)

            completed += 1

            print("\nENHANCED A: TWO STAGES\n")
            print(record_a["answer"])
            print(f"\nLatency: {latency_a:.2f} s")
            print(f"Words: {record_a['word_count']}")

            print("\nENHANCED B: THREE STAGES\n")
            print(record_b["answer"])
            print(f"\nLatency: {latency_b:.2f} s")
            print(f"Words: {record_b['word_count']}")

            print(
                f"\nProgress: {completed}/{total} "
                f"({completed / total * 100:.1f}%)"
            )

    for output, path in [
        (output_a, OUTPUT_A),
        (output_b, OUTPUT_B)
    ]:

        output["completed"] = True

        output["summary"] = summarize(
            output["results"]
        )

        save_json(path, output)

    print_summary("ENHANCED A", output_a)
    print_summary("ENHANCED B", output_b)

    print("\nResults saved to:")
    print(OUTPUT_A)
    print(OUTPUT_B)

    print("\nHeld-out questions evaluated: 0")

    print(
        "\nENHANCED DEVELOPMENT "
        "BENCHMARK COMPLETE"
    )


if __name__ == "__main__":
    main()