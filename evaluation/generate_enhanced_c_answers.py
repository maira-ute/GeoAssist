
import json
import sys
from pathlib import Path
from datetime import datetime, timezone
from time import perf_counter
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from llm_client import LLMClient

EVALUATION_DIR = ROOT / "evaluation"

INPUT_PATH = (
    EVALUATION_DIR / "retrieval_depth_dev.local.json"
)

OUTPUT_PATH = (
    EVALUATION_DIR / "enhanced_c_answers_dev.local.json"
)

TOP_K = 8
RUNS = 3
WORD_LIMIT = 120


def build_prompt(question, sources):

    context_parts = []

    for source in sources:

        metadata = source["metadata"]

        context_parts.append(
            f"[Source {source['source_number']}]\n"
            f"{metadata['title']} - {metadata['author']}, "
            f"PDF page {metadata['page_number']}\n"
            f"{source['text']}"
        )

    context = "\n\n".join(context_parts)

    return f"""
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


def save_results(output):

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


def main():

    if OUTPUT_PATH.exists():
        raise FileExistsError(
            f"Output already exists: {OUTPUT_PATH}"
        )

    with open(INPUT_PATH, encoding="utf-8") as file:
        dataset = json.load(file)

    if dataset["subset"] != "development":
        raise ValueError("Only development data is allowed.")

    questions = dataset["results"]

    if len(questions) != 8:
        raise ValueError("Expected eight development questions.")

    question_ids = [item["id"] for item in questions]

    if len(set(question_ids)) != 8:
        raise ValueError("Duplicate question IDs.")

    for question in questions:

        sources = question["sources"]

        if not question["baseline_top_3_match"]:
            raise ValueError("Baseline ranking mismatch.")

        if len(sources) != TOP_K:
            raise ValueError("Expected eight sources.")

        source_ids = [
            source["chunk_id"]
            for source in sources
        ]

        if len(set(source_ids)) != TOP_K:
            raise ValueError("Duplicate source IDs.")

        if source_ids != question["configurations"]["top_8"]:
            raise ValueError("Top-8 configuration mismatch.")

        if [
            source["source_number"]
            for source in sources
        ] != list(range(1, TOP_K + 1)):
            raise ValueError("Incorrect source numbering.")

    output = {
        "experiment": "answer_quality_optimization",
        "pipeline": "enhanced_c",
        "subset": "development",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "configuration": {
            "model": "llama3.2:3b",
            "temperature": 0.2,
            "num_predict": 256,
            "requested_word_limit": WORD_LIMIT,
            "retrieval_method": "semantic",
            "top_k": TOP_K,
            "runs": RUNS,
            "seed": None,
            "fixed_context": True,
            "warmup": True,
            "llm_calls_per_answer": 1
        },
        "question_count": len(questions),
        "expected_answer_count": len(questions) * RUNS,
        "completed": False,
        "results": []
    }

    llm = LLMClient()

    print("=" * 65)
    print("GEOASSIST - ENHANCED C ANSWER GENERATION")
    print("=" * 65)

    print("Development questions: 8")
    print("Retrieved sources per question: 8")
    print("Generation runs: 3")
    print("Expected answers: 24")

    print("\nWarming up the language model...")

    llm.generate("Reply with the word READY.")

    for run in range(1, RUNS + 1):

        print("\n" + "=" * 65)
        print(f"GENERATION RUN {run}/{RUNS}")
        print("=" * 65)

        for question in questions:

            question_id = question["id"]
            question_text = question["question"]
            sources = question["sources"]

            prompt = build_prompt(
                question_text,
                sources
            )

            start = perf_counter()

            answer = llm.generate(prompt)

            latency = perf_counter() - start

            word_count = len(answer.split())

            source_references = []

            for source in sources:

                metadata = source["metadata"]

                source_references.append(
                    f"[Source {source['source_number']}] "
                    f"{metadata['title']} - "
                    f"{metadata['author']}, "
                    f"PDF page {metadata['page_number']}"
                )

            record = {
                "id": question_id,
                "run": run,
                "category": question["category"],
                "question": question_text,
                "answer": answer,
                "sources": source_references,
                "source_chunk_ids": [
                    source["chunk_id"]
                    for source in sources
                ],
                "generation_latency_seconds": round(latency, 4),
                "word_count": word_count,
                "within_word_limit": word_count <= WORD_LIMIT
            }

            output["results"].append(record)

            save_results(output)

            print("\n" + "-" * 65)
            print(f"{question_id} | Run {run}")
            print("-" * 65)

            print(question_text)
            print(f"\nAnswer:\n{answer}")
            print(f"\nGeneration time: {latency:.2f} s")
            print(f"Word count: {word_count}")
            print(f"Within word limit: {word_count <= WORD_LIMIT}")

            print(
                f"Progress: {len(output['results'])}/"
                f"{output['expected_answer_count']}"
            )

    results = output["results"]

    latencies = [
        item["generation_latency_seconds"]
        for item in results
    ]

    word_counts = [
        item["word_count"]
        for item in results
    ]

    compliant_answers = sum(
        item["within_word_limit"]
        for item in results
    )

    output["summary"] = {
        "generated_answers": len(results),
        "mean_generation_latency_seconds": round(
            mean(latencies), 4
        ),
        "median_generation_latency_seconds": round(
            median(latencies), 4
        ),
        "total_generation_latency_seconds": round(
            sum(latencies), 4
        ),
        "mean_word_count": round(mean(word_counts), 4),
        "word_limit_compliant_answers": compliant_answers,
        "word_limit_compliance": (
            compliant_answers / len(results)
        )
    }

    output["completed"] = True

    save_results(output)

    print("\n" + "=" * 65)
    print("ENHANCED C GENERATION COMPLETE")
    print("=" * 65)

    print(f"Generated answers: {len(results)}")
    print(f"Mean generation latency: {mean(latencies):.2f} s")
    print(f"Median generation latency: {median(latencies):.2f} s")
    print(f"Total generation time: {sum(latencies):.2f} s")
    print(f"Mean word count: {mean(word_counts):.2f}")

    print(
        f"Word limit compliance: "
        f"{compliant_answers / len(results) * 100:.2f}%"
    )

    print("Held-out questions processed: 0")
    print(f"Results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
