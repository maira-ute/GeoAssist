
import json
import sys
import time
from pathlib import Path
from datetime import datetime, timezone
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from llm_client import LLMClient


CONTEXT_PATH = (
    ROOT / "evaluation" /
    "answer_quality_context_dev.local.json"
)

OUTPUT_PATH = (
    ROOT / "evaluation" /
    "baseline_answers_dev.local.json"
)

RUNS = 3
TOP_K = 3


def build_baseline_prompt(question, sources):
    """
    Reproduce the original GeoAssist prompt
    using the fixed retrieval context.
    """

    context_parts = []
    source_references = []

    for i, source in enumerate(sources):

        metadata = source["metadata"]

        reference = (
            f"{metadata['title']} - "
            f"{metadata['author']}, "
            f"PDF page {metadata['page_number']}"
        )

        context_parts.append(
            f"[Source {i + 1}]\n"
            f"{reference}\n"
            f"{source['text']}"
        )

        source_references.append(reference)

    context = "\n\n".join(context_parts)

    prompt = f"""
You are GeoAssist, a professional GIS knowledge assistant.

Answer the question using only the provided context.

Instructions:
- Provide a clear and concise GIS-specific answer.
- Do not invent facts or source references.
- Cite relevant sources using [Source 1], [Source 2], etc.
- If the context is insufficient, say so.
- Limit your answer to 120 words.

Context:
{context}

Question:
{question}

Answer:
"""

    return prompt, source_references


def save_results(data):
    """
    Save progress safely after each generated answer.
    """

    temporary_path = OUTPUT_PATH.with_suffix(".tmp")

    with open(
        temporary_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_path.replace(OUTPUT_PATH)


def main():

    if OUTPUT_PATH.exists():
        raise FileExistsError(
            f"Output already exists: {OUTPUT_PATH}\n"
            "Existing experimental results will not "
            "be overwritten."
        )

    with open(
        CONTEXT_PATH,
        encoding="utf-8"
    ) as file:
        context_data = json.load(file)

    questions = context_data["results"]

    if context_data["subset"] != "development":
        raise ValueError("Unexpected dataset subset.")

    if len(questions) != 8:
        raise ValueError(
            "Expected exactly 8 development questions."
        )

    if len({q["id"] for q in questions}) != 8:
        raise ValueError("Duplicate question IDs.")

    for question in questions:

        if question["subset"] != "development":
            raise ValueError(
                "Non-development question detected."
            )

        sources = question["sources"]

        if len(sources) != TOP_K:
            raise ValueError(
                f"Incorrect retrieval depth: "
                f"{question['id']}"
            )

        if len({s["chunk_id"] for s in sources}) != TOP_K:
            raise ValueError("Duplicate source chunks.")

        if [s["source_number"] for s in sources] != [1, 2, 3]:
            raise ValueError("Incorrect source order.")

    llm = LLMClient()

    total_answers = len(questions) * RUNS

    output = {
        "experiment": "answer_quality_optimization",
        "pipeline": "baseline",
        "subset": "development",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "configuration": {
            "model": llm.model,
            "temperature": 0.2,
            "num_predict": 256,
            "requested_word_limit": 120,
            "retrieval_method": "semantic",
            "top_k": TOP_K,
            "runs": RUNS,
            "seed": None,
            "fixed_context": True,
            "warmup": True
        },
        "question_count": len(questions),
        "expected_answer_count": total_answers,
        "completed": False,
        "results": []
    }

    print("=" * 65)
    print("GEOASSIST - BASELINE ANSWER GENERATION")
    print("=" * 65)

    print(f"\nModel: {llm.model}")
    print(f"Development questions: {len(questions)}")
    print(f"Repetitions: {RUNS}")
    print(f"Total answers: {total_answers}")
    print("Held-out questions: excluded")

    # Warm up the local model before measuring latency.
    print("\nWarming up the language model...")

    llm.generate("Reply with the word READY.")

    print("Warm-up complete.")

    experiment_start = time.perf_counter()

    completed_answers = 0
    latencies = []
    word_counts = []

    for run_number in range(1, RUNS + 1):

        print("\n" + "=" * 65)
        print(f"RUN {run_number}/{RUNS}")
        print("=" * 65)

        for question in questions:

            question_id = question["id"]
            question_text = question["question"]

            prompt, references = build_baseline_prompt(
                question_text,
                question["sources"]
            )

            print(
                f"\n[{completed_answers + 1}/"
                f"{total_answers}] {question_id}"
            )

            print(question_text)

            # Measure generation only, excluding retrieval.
            start = time.perf_counter()

            answer = llm.generate(prompt)

            latency = time.perf_counter() - start

            word_count = len(answer.split())

            result = {
                "id": question_id,
                "run": run_number,
                "category": question["category"],
                "question": question_text,
                "answer": answer,
                "sources": references,
                "source_chunk_ids": [
                    source["chunk_id"]
                    for source in question["sources"]
                ],
                "generation_latency_seconds": round(
                    latency, 4
                ),
                "word_count": word_count,
                "within_word_limit": word_count <= 120
            }

            output["results"].append(result)

            latencies.append(latency)
            word_counts.append(word_count)

            completed_answers += 1

            save_results(output)

            print("\nAnswer:")
            print(answer)

            print(f"\nLatency: {latency:.2f} seconds")
            print(f"Word count: {word_count}")

            if word_count > 120:
                print("Warning: requested word limit exceeded.")

    total_duration = (
        time.perf_counter() - experiment_start
    )

    output["completed"] = True

    output["summary"] = {
        "generated_answers": completed_answers,
        "mean_generation_latency_seconds": round(
            mean(latencies), 4
        ),
        "median_generation_latency_seconds": round(
            median(latencies), 4
        ),
        "minimum_generation_latency_seconds": round(
            min(latencies), 4
        ),
        "maximum_generation_latency_seconds": round(
            max(latencies), 4
        ),
        "mean_word_count": round(
            mean(word_counts), 2
        ),
        "answers_within_word_limit": sum(
            count <= 120
            for count in word_counts
        ),
        "total_experiment_duration_seconds": round(
            total_duration, 2
        ),
        "held_out_questions_processed": 0
    }

    save_results(output)

    print("\n" + "=" * 65)
    print("BASELINE GENERATION COMPLETE")
    print("=" * 65)

    print(f"Generated answers: {completed_answers}")

    print(
        f"Mean generation latency: "
        f"{mean(latencies):.2f} seconds"
    )

    print(
        f"Median generation latency: "
        f"{median(latencies):.2f} seconds"
    )

    print(
        f"Mean word count: "
        f"{mean(word_counts):.2f}"
    )

    print(
        f"Answers within word limit: "
        f"{output['summary']['answers_within_word_limit']}"
        f"/{total_answers}"
    )

    print(
        f"Total experiment duration: "
        f"{total_duration:.2f} seconds"
    )

    print("Held-out questions processed: 0")
    print(f"\nOutput file: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
