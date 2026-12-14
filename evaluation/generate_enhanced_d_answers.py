
import json
import sys
import time
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from llm_client import LLMClient

INPUT_PATH = ROOT / "evaluation/retrieval_depth_dev.local.json"
OUTPUT_PATH = ROOT / "evaluation/enhanced_d_answers_dev.local.json"

RUNS = 3
TOP_K = 8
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
You are GeoAssist, a GIS knowledge assistant.

Answer the question directly in 60-100 words.
Use only information supported by the sources.

Rules:
- Address every part of the question.
- Select only directly relevant evidence.
- Combine complementary facts from different sources.
- Preserve important technical distinctions and conditions.
- Cite each factual statement using [Source N].
- Cite only sources that support that specific statement.
- Do not list unrelated sources.
- If sources conflict, acknowledge the uncertainty.
- If evidence is missing, state what cannot be established.
- Do not invent facts, examples, or procedures.
- Avoid repetition, introductions, and conclusions.
- Never exceed 120 words.

Context:
{context}

Question:
{question}

Provide only the final answer:
"""


def save_results(data):
    temp_path = OUTPUT_PATH.with_suffix(".tmp")

    temp_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    temp_path.replace(OUTPUT_PATH)


def main():

    if OUTPUT_PATH.exists():
        raise FileExistsError(
            f"Results already exist: {OUTPUT_PATH}"
        )

    dataset = json.loads(
        INPUT_PATH.read_text(encoding="utf-8")
    )

    questions = dataset["results"]

    if dataset["subset"] != "development":
        raise ValueError("Expected development dataset.")

    if len(questions) != 8:
        raise ValueError("Expected eight development questions.")

    if len({q["id"] for q in questions}) != 8:
        raise ValueError("Duplicate question IDs.")

    for item in questions:

        sources = item["sources"]

        if not item["baseline_top_3_match"]:
            raise ValueError("Baseline context mismatch.")

        if len(sources) != TOP_K:
            raise ValueError("Expected eight sources.")

        if len({s["chunk_id"] for s in sources}) != TOP_K:
            raise ValueError("Duplicate source IDs.")

        if [s["source_number"] for s in sources] != list(
            range(1, TOP_K + 1)
        ):
            raise ValueError("Incorrect source ordering.")

    results = {
        "experiment": "answer_quality_optimization",
        "pipeline": "enhanced_d",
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
            "llm_calls_per_answer": 1,
            "prompt_version": "evidence_focused_single_stage"
        },
        "question_count": len(questions),
        "expected_answer_count": len(questions) * RUNS,
        "completed": False,
        "results": []
    }

    print("=" * 65)
    print("GEOASSIST - ENHANCED D ANSWER GENERATION")
    print("=" * 65)

    print("Development questions: 8")
    print("Retrieved sources per question: 8")
    print("Generation runs: 3")
    print("Expected answers: 24")
    print("Held-out questions used: 0")

    llm = LLMClient()

    print("\nWarming up the language model...")
    llm.generate("Reply with the word READY.")

    for run in range(1, RUNS + 1):

        print(f"\n{'=' * 65}")
        print(f"RUN {run}/{RUNS}")
        print("=" * 65)

        for item in questions:

            question = item["question"]
            sources = item["sources"]

            prompt = build_prompt(question, sources)

            start = time.perf_counter()
            answer = llm.generate(prompt)
            latency = time.perf_counter() - start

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
                "id": item["id"],
                "run": run,
                "category": item["category"],
                "question": question,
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

            results["results"].append(record)

            save_results(results)

            print(f"\nQuestion: {item['id']}")
            print(question)
            print(f"\nAnswer:\n{answer}")
            print(f"\nLatency: {latency:.2f} seconds")
            print(f"Word count: {word_count}")
            print(f"Within word limit: {word_count <= WORD_LIMIT}")

            print(
                f"Progress: {len(results['results'])}/"
                f"{results['expected_answer_count']}"
            )

    records = results["results"]

    total_latency = sum(
        record["generation_latency_seconds"]
        for record in records
    )

    mean_latency = total_latency / len(records)

    mean_word_count = sum(
        record["word_count"]
        for record in records
    ) / len(records)

    compliant_answers = sum(
        record["within_word_limit"]
        for record in records
    )

    compliance_rate = compliant_answers / len(records)

    results["summary"] = {
        "generated_answers": len(records),
        "total_generation_latency_seconds": round(
            total_latency, 4
        ),
        "mean_generation_latency_seconds": round(
            mean_latency, 4
        ),
        "mean_word_count": round(mean_word_count, 4),
        "word_limit_compliant_answers": compliant_answers,
        "word_limit_compliance": compliance_rate
    }

    results["completed"] = True

    save_results(results)

    print("\n" + "=" * 65)
    print("ENHANCED D GENERATION COMPLETE")
    print("=" * 65)

    print(f"Generated answers: {len(records)}")
    print(f"Total generation time: {total_latency:.2f} s")
    print(f"Mean generation latency: {mean_latency:.2f} s")
    print(f"Mean word count: {mean_word_count:.2f}")
    print(f"Word limit compliance: {compliance_rate:.2%}")
    print("Held-out questions used: 0")
    print(f"Results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
