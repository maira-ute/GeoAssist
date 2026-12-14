import json
import sys
import time
from pathlib import Path
from datetime import datetime, timezone
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from llm_client import LLMClient

from generate_baseline_answers import build_baseline_prompt
from generate_enhanced_d_answers import build_prompt as build_enhanced_prompt


EVALUATION_DIR = ROOT / "evaluation"

RUNS = 3
QUESTION_COUNT = 12
WORD_LIMIT = 120

PIPELINES = {
    "baseline": {
        "context_path": (
            EVALUATION_DIR / "answer_quality_context_heldout.local.json"
        ),
        "output_path": (
            EVALUATION_DIR / "baseline_answers_heldout.local.json"
        ),
        "top_k": 3,
        "prompt_builder": build_baseline_prompt
    },
    "enhanced_d": {
        "context_path": (
            EVALUATION_DIR / "retrieval_depth_heldout.local.json"
        ),
        "output_path": (
            EVALUATION_DIR / "enhanced_d_answers_heldout.local.json"
        ),
        "top_k": 8,
        "prompt_builder": build_enhanced_prompt
    }
}


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    temporary_path = path.with_suffix(".tmp")

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    temporary_path.replace(path)


def validate_context(context, top_k):

    if context["subset"] != "heldout":
        raise ValueError("Incorrect dataset subset.")

    questions = context["results"]

    if len(questions) != QUESTION_COUNT:
        raise ValueError("Incorrect question count.")

    if len({q["id"] for q in questions}) != QUESTION_COUNT:
        raise ValueError("Duplicate question IDs.")

    expected_ids = {
        f"AQ{i:03d}" for i in range(9, 21)
    }

    if {q["id"] for q in questions} != expected_ids:
        raise ValueError("Unexpected held-out question IDs.")

    for question in questions:

        sources = question["sources"]

        if len(sources) != top_k:
            raise ValueError("Incorrect retrieval depth.")

        ids = [source["chunk_id"] for source in sources]

        if len(set(ids)) != top_k:
            raise ValueError("Duplicate retrieved passages.")

        numbers = [
            source["source_number"] for source in sources
        ]

        if numbers != list(range(1, top_k + 1)):
            raise ValueError("Incorrect source numbering.")

    return {
        question["id"]: question
        for question in questions
    }


def initialize_results(pipeline, top_k):

    return {
        "experiment": "answer_quality_optimization",
        "pipeline": pipeline,
        "subset": "heldout",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "configuration": {
            "model": "llama3.2:3b",
            "temperature": 0.2,
            "num_predict": 256,
            "requested_word_limit": WORD_LIMIT,
            "retrieval_method": "semantic",
            "top_k": top_k,
            "runs": RUNS,
            "seed": None,
            "fixed_context": True,
            "warmup": True,
            "llm_calls_per_answer": 1,
            "execution_order": "alternating",
            "prompt_version": (
                "original_baseline"
                if pipeline == "baseline"
                else "evidence_focused_single_stage"
            )
        },
        "question_count": QUESTION_COUNT,
        "expected_answer_count": QUESTION_COUNT * RUNS,
        "completed": False,
        "results": []
    }


def format_sources(sources):

    references = []

    for source in sources:

        metadata = source["metadata"]

        references.append(
            f"[Source {source['source_number']}] "
            f"{metadata['title']} - "
            f"{metadata['author']}, "
            f"PDF page {metadata['page_number']}"
        )

    return references


def summarize(records):

    latencies = [
        record["generation_latency_seconds"]
        for record in records
    ]

    word_counts = [
        record["word_count"]
        for record in records
    ]

    compliant = sum(
        record["within_word_limit"]
        for record in records
    )

    return {
        "generated_answers": len(records),
        "total_generation_latency_seconds": sum(latencies),
        "mean_generation_latency_seconds": mean(latencies),
        "median_generation_latency_seconds": median(latencies),
        "mean_word_count": mean(word_counts),
        "word_limit_compliant_answers": compliant,
        "word_limit_compliance": compliant / len(records)
    }


def main():

    contexts = {}
    outputs = {}

    for pipeline, config in PIPELINES.items():

        context = load_json(config["context_path"])

        contexts[pipeline] = validate_context(
            context,
            config["top_k"]
        )

        fresh = initialize_results(pipeline, config["top_k"])
        path = config["output_path"]
        output = load_json(path) if path.exists() else fresh
        for field in ("experiment", "pipeline", "subset", "configuration",
                      "question_count", "expected_answer_count"):
            if output[field] != fresh[field]:
                raise ValueError(f"Existing results mismatch: {pipeline}, {field}")
        seen = set()
        for record in output["results"]:
            key = (record["id"], record["run"])
            if key in seen or key[0] not in contexts[pipeline] or type(key[1]) is not int or not 1 <= key[1] <= RUNS:
                raise ValueError(f"Invalid or duplicate record: {pipeline}, {key}")
            question = contexts[pipeline][key[0]]
            sources = question["sources"]
            if (record["question"] != question["question"]
                or record["category"] != question["category"]
                or record["source_chunk_ids"] != [source["chunk_id"] for source in sources]
                or record["sources"] != format_sources(sources)
                or not isinstance(record["answer"], str)
                or record["word_count"] != len(record["answer"].split())
                or record["within_word_limit"] != (record["word_count"] <= WORD_LIMIT)
                or not isinstance(record["generation_latency_seconds"], (int, float))
                or not 0 <= record["generation_latency_seconds"] < float("inf")):
                raise ValueError(f"Existing answer mismatch: {pipeline}, {key}")
            seen.add(key)
        if output["completed"] and len(seen) != QUESTION_COUNT * RUNS:
            raise ValueError(f"Incomplete results marked complete: {pipeline}")
        outputs[pipeline] = output

    completed_keys = {
        pipeline: {(r["id"], r["run"]) for r in output["results"]}
        for pipeline, output in outputs.items()
    }

    question_ids = sorted(contexts["baseline"])

    if question_ids != sorted(contexts["enhanced_d"]):
        raise ValueError("Question IDs do not match.")

    # Validate identical questions and nested contexts.
    for question_id in question_ids:

        baseline = contexts["baseline"][question_id]
        enhanced = contexts["enhanced_d"][question_id]

        for field in [
            "question",
            "category",
            "expected_elements"
        ]:
            if baseline[field] != enhanced[field]:
                raise ValueError(
                    f"Question mismatch: {question_id}"
                )

        if baseline["sources"] != enhanced["sources"][:3]:
            raise ValueError(
                f"Nested context mismatch: {question_id}"
            )

    print("=" * 65)
    print("GEOASSIST - FINAL HELD-OUT ANSWER GENERATION")
    print("=" * 65)

    print(f"Held-out questions: {QUESTION_COUNT}")
    print(f"Generation runs: {RUNS}")
    print("Configurations: Baseline and Enhanced D")
    print(f"Expected total answers: {QUESTION_COUNT * RUNS * 2}")
    print("Development questions used: 0")
    print("Context validation passed.")

    llm = LLMClient()

    print("\nWarming up the language model...")
    llm.generate("Reply with the word READY.")

    completed = sum(len(keys) for keys in completed_keys.values())
    print(f"Previously saved answers: {completed}")
    print(f"Remaining answers: {QUESTION_COUNT * RUNS * 2 - completed}")
    total = QUESTION_COUNT * RUNS * 2

    experiment_start = time.perf_counter()

    for run in range(1, RUNS + 1):

        print("\n" + "=" * 65)
        print(f"RUN {run}/{RUNS}")
        print("=" * 65)

        for index, question_id in enumerate(question_ids):

            # Alternate which configuration runs first.
            if (index + run) % 2 == 0:
                order = ["baseline", "enhanced_d"]
            else:
                order = ["enhanced_d", "baseline"]

            for pipeline in order:

                if (question_id, run) in completed_keys[pipeline]:
                    print(f"Skipping saved answer: {pipeline}, {question_id}, run {run}")
                    continue

                config = PIPELINES[pipeline]
                question = contexts[pipeline][question_id]

                sources = question["sources"]

                prompt = config["prompt_builder"](
                    question["question"], sources
                )
                if isinstance(prompt, tuple):
                    prompt = prompt[0]
                if not isinstance(prompt, str):
                    raise TypeError("The generation prompt must be a string.")

                print(f"\nPipeline: {pipeline}")
                print(f"Question: {question_id}")
                print(question["question"])

                start = time.perf_counter()

                answer = llm.generate(prompt)

                latency = time.perf_counter() - start

                word_count = len(answer.split())

                record = {
                    "id": question_id,
                    "run": run,
                    "category": question["category"],
                    "question": question["question"],
                    "answer": answer,
                    "sources": format_sources(sources),
                    "source_chunk_ids": [
                        source["chunk_id"]
                        for source in sources
                    ],
                    "generation_latency_seconds": round(
                        latency, 4
                    ),
                    "word_count": word_count,
                    "within_word_limit": (
                        word_count <= WORD_LIMIT
                    )
                }

                outputs[pipeline]["results"].append(record)

                save_json(
                    config["output_path"],
                    outputs[pipeline]
                )

                completed_keys[pipeline].add((question_id, run))
                completed += 1

                print(f"\nAnswer:\n{answer}")
                print(f"\nLatency: {latency:.2f} seconds")
                print(f"Word count: {word_count}")
                print(f"Progress: {completed}/{total}")

    for pipeline, config in PIPELINES.items():

        output = outputs[pipeline]

        if len(output["results"]) != QUESTION_COUNT * RUNS:
            raise ValueError("Incomplete generation results.")

        output["summary"] = summarize(output["results"])
        output["completed"] = True

        save_json(config["output_path"], output)

    elapsed = time.perf_counter() - experiment_start

    print("\n" + "=" * 65)
    print("HELD-OUT ANSWER GENERATION COMPLETE")
    print("=" * 65)

    for pipeline, output in outputs.items():

        summary = output["summary"]

        print(f"\n{pipeline.upper()}")
        print("-" * 65)

        print(
            f"Generated answers: "
            f"{summary['generated_answers']}"
        )

        print(
            f"Mean generation latency: "
            f"{summary['mean_generation_latency_seconds']:.2f} s"
        )

        print(
            f"Median generation latency: "
            f"{summary['median_generation_latency_seconds']:.2f} s"
        )

        print(
            f"Mean word count: "
            f"{summary['mean_word_count']:.2f}"
        )

        print(
            f"Word limit compliance: "
            f"{summary['word_limit_compliance'] * 100:.2f}%"
        )

        print(
            f"Results saved to: "
            f"{PIPELINES[pipeline]['output_path']}"
        )

    print(f"\nTotal generated answers: {completed}")
    print(f"Current session generation-loop time: {elapsed / 60:.2f} minutes")
    print("Development questions used: 0")


if __name__ == "__main__":
    main()