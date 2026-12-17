
import json
import sys
import time
import random
import statistics
from pathlib import Path
from collections import Counter


ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

import chromadb

from embeddings_client import EmbeddingsClient


EVALUATION_FOLDER = ROOT / "evaluation"

QUESTIONS_PATH = (
    EVALUATION_FOLDER / "enrichment_questions.json"
)

RESULTS_PATH = (
    EVALUATION_FOLDER / "enrichment_retrieval_results.json"
)

CANDIDATES_PATH = (
    EVALUATION_FOLDER / "enrichment_candidates.local.json"
)

BASELINE_DB = "data/chroma_db_expanded"
ENRICHED_DB = "data/chroma_db_enriched"

COLLECTION_NAME = "gis_knowledge"

TOP_K = 3
RUNS = 3
SEED = 42


print("=" * 65)
print("KNOWLEDGE ENRICHMENT BENCHMARK")
print("=" * 65)


# Step 1: Load evaluation questions.

questions = json.loads(
    QUESTIONS_PATH.read_text(encoding="utf-8-sig")
)

if len(questions) != 30:
    raise ValueError("Expected 30 questions")

if len({q["id"] for q in questions}) != 30:
    raise ValueError("Question IDs must be unique")


# Step 2: Initialize retrieval configurations.

print("\nLoading embedding model...")

embedding_client = EmbeddingsClient()

baseline_client = chromadb.PersistentClient(
    path=BASELINE_DB
)

enriched_client = chromadb.PersistentClient(
    path=ENRICHED_DB
)

collections = {
    "baseline": baseline_client.get_collection(
        name=COLLECTION_NAME
    ),
    "enhanced_e": enriched_client.get_collection(
        name=COLLECTION_NAME
    )
}

if collections["baseline"].count() != 6099:
    raise ValueError("Unexpected baseline collection size")

if collections["enhanced_e"].count() != 7007:
    raise ValueError("Unexpected enriched collection size")

print(
    f"Baseline chunks: "
    f"{collections['baseline'].count()}"
)

print(
    f"Enhanced E chunks: "
    f"{collections['enhanced_e'].count()}"
)

# Check collection distance metrics.

def get_distance_metric(collection):

    config = collection.configuration or {}

    hnsw = config.get("hnsw") or {}

    return hnsw.get("space", "l2")


baseline_metric = get_distance_metric(
    collections["baseline"]
)

enriched_metric = get_distance_metric(
    collections["enhanced_e"]
)

if baseline_metric != enriched_metric:
    raise ValueError(
        "Collection distance metrics do not match"
    )

print(f"Distance metric: {baseline_metric}")


# Step 3: Prepare shared query embeddings.

print("\nPreparing query embeddings...")

query_embeddings = {}

for item in questions:

    query_embeddings[item["id"]] = (
        embedding_client.embed(
            [item["question"]]
        )
    )


# Step 4: Define retrieval function.

def retrieve(collection, embedding):

    start = time.perf_counter()

    result = collection.query(
        query_embeddings=embedding,
        n_results=TOP_K,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    elapsed = time.perf_counter() - start

    ids = result["ids"][0]

    if len(ids) != TOP_K:
        raise ValueError(
            "Unexpected number of retrieved passages"
        )

    if len(set(ids)) != TOP_K:
        raise ValueError(
            "Duplicate retrieved chunk IDs"
        )

    passages = []

    for index, chunk_id in enumerate(ids):

        metadata = result["metadatas"][0][index]

        passages.append({
            "chunk_id": chunk_id,
            "text": result["documents"][0][index],
            "metadata": metadata
        })

    return {
        "chunk_ids": ids,
        "distances": result["distances"][0],
        "query_latency_seconds": elapsed,
        "passages": passages
    }


# Step 5: Warm up both databases.

print("\nWarming up collections...")

warmup_embedding = embedding_client.embed(
    ["Geographic information systems"]
)

for collection in collections.values():

    retrieve(
        collection,
        warmup_embedding
    )


# Step 6: Execute repeated retrieval runs.

run_results = []

candidate_pool = {
    item["id"]: {}
    for item in questions
}

latencies = {
    "baseline": [],
    "enhanced_e": []
}

source_counts = {
    "baseline": Counter(),
    "enhanced_e": Counter()
}

for run in range(1, RUNS + 1):

    print("\n" + "=" * 65)
    print(f"RUN {run}/{RUNS}")
    print("=" * 65)

    current_results = []

    for index, item in enumerate(questions):

        question_id = item["id"]

        embedding = query_embeddings[
            question_id
        ]

        # Alternate configuration order.

        if (index + run) % 2 == 0:

            order = [
                "baseline",
                "enhanced_e"
            ]

        else:

            order = [
                "enhanced_e",
                "baseline"
            ]

        record = {
            "id": question_id,
            "category": item["category"],
            "question": item["question"]
        }

        for pipeline in order:

            result = retrieve(
                collections[pipeline],
                embedding
            )

            latencies[pipeline].append(
                result["query_latency_seconds"]
            )

            record[pipeline] = {
                "chunk_ids": result["chunk_ids"],
                "distances": result["distances"],
                "query_latency_seconds": round(
                    result["query_latency_seconds"],
                    6
                )
            }

            for passage in result["passages"]:

                chunk_id = passage["chunk_id"]

                metadata = passage["metadata"]

                source_group = metadata.get(
                    "source_group",
                    "gis_textbooks"
                )

                source_counts[pipeline][
                    source_group
                ] += 1

                pool = candidate_pool[question_id]

                if chunk_id in pool:

                    if (
                        pool[chunk_id]["text"]
                        != passage["text"]
                    ):
                        raise ValueError(
                            f"Inconsistent chunk text: "
                            f"{chunk_id}"
                        )

                else:

                    pool[chunk_id] = {
                        "chunk_id": chunk_id,
                        "text": passage["text"],
                        "title": metadata.get("title"),
                        "source_group": source_group,
                        "section": metadata.get("section"),
                        "page_number": metadata.get(
                            "page_number"
                        ),
                        "review_status": metadata.get(
                            "review_status"
                        ),
                        "relevant": None
                    }

        current_results.append(record)

        print(
            f"[{index + 1:02d}/30] "
            f"{question_id} completed"
        )

    run_results.append({
        "run": run,
        "results": current_results
    })


# Step 7: Calculate retrieval stability.

stability = {}

for pipeline in collections:

    exact_matches = 0
    selection_matches = 0

    for index in range(len(questions)):

        rankings = [
            run["results"][index][pipeline]["chunk_ids"]
            for run in run_results
        ]

        if all(
            ranking == rankings[0]
            for ranking in rankings
        ):
            exact_matches += 1

        if all(
            set(ranking) == set(rankings[0])
            for ranking in rankings
        ):
            selection_matches += 1

    stability[pipeline] = {
        "exact_ranking_stability_percent": (
            exact_matches / len(questions) * 100
        ),
        "selection_stability_percent": (
            selection_matches / len(questions) * 100
        )
    }


# Step 8: Prepare deduplicated annotation pool.

rng = random.Random(SEED)

pooled_candidates = []

for item in questions:

    candidates = list(
        candidate_pool[item["id"]].values()
    )

    candidates.sort(
        key=lambda candidate: candidate["chunk_id"]
    )

    rng.shuffle(candidates)

    pooled_candidates.append({
        "id": item["id"],
        "category": item["category"],
        "question": item["question"],
        "candidates": candidates
    })

unique_pairs = sum(
    len(item["candidates"])
    for item in pooled_candidates
)

total_occurrences = (
    len(questions) * RUNS * TOP_K * 2
)

reduction = (
    1 - unique_pairs / total_occurrences
) * 100


# Step 9: Calculate performance statistics.

summary = {}

for pipeline in collections:

    summary[pipeline] = {
        "mean_query_latency_ms": round(
            statistics.mean(
                latencies[pipeline]
            ) * 1000,
            4
        ),
        "median_query_latency_ms": round(
            statistics.median(
                latencies[pipeline]
            ) * 1000,
            4
        ),
        "source_distribution": dict(
            source_counts[pipeline]
        ),
        **stability[pipeline]
    }


# Step 10: Save benchmark results.

output = {
    "experiment": "knowledge_base_enrichment",
    "question_count": len(questions),
    "runs": RUNS,
    "top_k": TOP_K,
    "embedding_model": "all-MiniLM-L6-v2",
    "distance_metric": baseline_metric,
    "retrieval_operations": (
        len(questions) * RUNS * 2
    ),
    "total_passage_occurrences": total_occurrences,
    "unique_question_passage_pairs": unique_pairs,
    "annotation_reduction_percent": round(
        reduction, 2
    ),
    "summary": summary,
    "run_results": run_results
}


def save_json(path, data):

    temporary_path = path.with_suffix(".tmp")

    temporary_path.write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    temporary_path.replace(path)


save_json(
    RESULTS_PATH,
    output
)

save_json(
    CANDIDATES_PATH,
    pooled_candidates
)


# Step 11: Print final summary.

print("\n" + "=" * 65)
print("ENRICHMENT BENCHMARK SUMMARY")
print("=" * 65)

print(f"Questions: {len(questions)}")
print(f"Repeated runs: {RUNS}")

print(
    f"Retrieval operations: "
    f"{len(questions) * RUNS * 2}"
)

print(
    f"Total passage occurrences: "
    f"{total_occurrences}"
)

print(
    f"Unique question-passage pairs: "
    f"{unique_pairs}"
)

print(
    f"Annotation workload reduction: "
    f"{reduction:.2f}%"
)

for pipeline, metrics in summary.items():

    print(f"\n{pipeline.upper()}")

    print(
        f"Mean query latency: "
        f"{metrics['mean_query_latency_ms']:.4f} ms"
    )

    print(
        f"Median query latency: "
        f"{metrics['median_query_latency_ms']:.4f} ms"
    )

    print(
        f"Exact ranking stability: "
        f"{metrics['exact_ranking_stability_percent']:.2f}%"
    )

    print(
        f"Selection stability: "
        f"{metrics['selection_stability_percent']:.2f}%"
    )

    print("Source distribution:")

    for source, count in (
        metrics["source_distribution"].items()
    ):
        print(f"  {source}: {count}")

print(f"\nResults saved to: {RESULTS_PATH}")

print(f"Candidates saved to: {CANDIDATES_PATH}")

print("\nENRICHMENT BENCHMARK COMPLETED")
