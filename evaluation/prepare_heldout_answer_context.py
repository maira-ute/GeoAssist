import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from search_knowledge import search_knowledge

EVALUATION_DIR = ROOT / "evaluation"

QUESTIONS_PATH = EVALUATION_DIR / "answer_quality_questions.json"

BASELINE_PATH = (
    EVALUATION_DIR / "answer_quality_context_heldout.local.json"
)

ENHANCED_PATH = (
    EVALUATION_DIR / "retrieval_depth_heldout.local.json"
)

EXPECTED_QUESTIONS = 12
BASELINE_TOP_K = 3
ENHANCED_TOP_K = 8


def save_json(path, data):
    temporary_path = path.with_suffix(".tmp")

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    temporary_path.replace(path)


def main():

    if BASELINE_PATH.exists() or ENHANCED_PATH.exists():
        raise FileExistsError(
            "Held-out context already exists. "
            "Existing experimental data will not be overwritten."
        )

    with open(QUESTIONS_PATH, encoding="utf-8") as file:
        questions = json.load(file)

    heldout_questions = [
        question
        for question in questions
        if question["subset"] == "held_out"
    ]

    if len(heldout_questions) != EXPECTED_QUESTIONS:
        raise ValueError(
            f"Expected 12 held-out questions, "
            f"found {len(heldout_questions)}."
        )

    if len({q["id"] for q in heldout_questions}) != EXPECTED_QUESTIONS:
        raise ValueError("Duplicate question IDs.")

    baseline_results = []
    enhanced_results = []

    print("=" * 65)
    print("GEOASSIST - HELD-OUT CONTEXT PREPARATION")
    print("=" * 65)

    print(f"Held-out questions: {len(heldout_questions)}")
    print(f"Baseline retrieval depth: {BASELINE_TOP_K}")
    print(f"Enhanced D retrieval depth: {ENHANCED_TOP_K}")

    for index, question in enumerate(heldout_questions, start=1):

        print(f"\n[{index}/12] {question['id']}")
        print(question["question"])

        start = time.perf_counter()

        retrieved = search_knowledge(
            question["question"],
            top_k=ENHANCED_TOP_K
        )

        latency = time.perf_counter() - start

        ids = retrieved["ids"][0]
        documents = retrieved["documents"][0]
        metadatas = retrieved["metadatas"][0]
        distances = retrieved["distances"][0]

        if not all(
            len(values) == ENHANCED_TOP_K
            for values in [ids, documents, metadatas, distances]
        ):
            raise ValueError("Incorrect retrieval result count.")

        if len(set(ids)) != ENHANCED_TOP_K:
            raise ValueError("Duplicate retrieved passages.")

        sources = []

        for rank in range(ENHANCED_TOP_K):

            sources.append({
                "source_number": rank + 1,
                "chunk_id": ids[rank],
                "text": documents[rank],
                "metadata": metadatas[rank],
                "distance": float(distances[rank])
            })

        common = {
            "id": question["id"],
            "subset": "heldout",
            "category": question["category"],
            "question": question["question"],
            "expected_elements": question["expected_elements"]
        }

        baseline_results.append({
            **common,
            "sources": sources[:BASELINE_TOP_K]
        })

        enhanced_results.append({
            **common,
            "top_8_retrieval_latency_seconds": round(latency, 4),
            "sources": sources,
            "configurations": {
                "top_3": ids[:3],
                "top_5": ids[:5],
                "top_8": ids
            }
        })

        print(f"Retrieved passages: {len(sources)}")
        print(f"Retrieval time: {latency:.2f} s")

    baseline_context = {
        "subset": "heldout",
        "retrieval_method": "semantic",
        "question_count": EXPECTED_QUESTIONS,
        "top_k": BASELINE_TOP_K,
        "results": baseline_results
    }

    enhanced_context = {
        "experiment": "heldout_answer_quality",
        "subset": "heldout",
        "retrieval_method": "semantic",
        "question_count": EXPECTED_QUESTIONS,
        "top_k_values": [3, 8],
        "results": enhanced_results
    }

    save_json(BASELINE_PATH, baseline_context)
    save_json(ENHANCED_PATH, enhanced_context)

    print("\n" + "=" * 65)
    print("HELD-OUT CONTEXT PREPARATION COMPLETE")
    print("=" * 65)

    print(f"Questions prepared: {EXPECTED_QUESTIONS}")
    print(f"Baseline passage occurrences: {12 * 3}")
    print(f"Enhanced D passage occurrences: {12 * 8}")
    print("Development questions used: 0")
    print("Generated answers: 0")

    print(f"\nBaseline context: {BASELINE_PATH}")
    print(f"Enhanced D context: {ENHANCED_PATH}")


if __name__ == "__main__":
    main()