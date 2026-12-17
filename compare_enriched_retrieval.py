
import json
import time
from pathlib import Path

import chromadb

from embeddings_client import EmbeddingsClient


BASELINE_DB = "data/chroma_db_expanded"
ENRICHED_DB = "data/chroma_db_enriched"

COLLECTION_NAME = "gis_knowledge"
TOP_K = 3

OUTPUT_PATH = Path(
    "evaluation/enrichment_pilot.local.json"
)

QUESTIONS = [
    {
        "id": "EP001",
        "category": "gis_fundamentals",
        "question": (
            "What is the purpose of a spatial index?"
        )
    },
    {
        "id": "EP002",
        "category": "qgis",
        "question": (
            "What is the difference between Clip "
            "and Difference in QGIS?"
        )
    },
    {
        "id": "EP003",
        "category": "arcgis_enterprise",
        "question": (
            "What is the difference between hosted "
            "and referenced feature layers?"
        )
    },
    {
        "id": "EP004",
        "category": "arcpy",
        "question": (
            "How can an UpdateCursor be used "
            "to modify feature attributes?"
        )
    },
    {
        "id": "EP005",
        "category": "data_quality",
        "question": (
            "What is the difference between geometry "
            "validation and topology validation?"
        )
    }
]


print("Loading embedding model...")

embedding_client = EmbeddingsClient()

baseline_client = chromadb.PersistentClient(
    path=BASELINE_DB
)

enriched_client = chromadb.PersistentClient(
    path=ENRICHED_DB
)

baseline_collection = baseline_client.get_collection(
    name=COLLECTION_NAME
)

enriched_collection = enriched_client.get_collection(
    name=COLLECTION_NAME
)

print(
    f"Baseline chunks: "
    f"{baseline_collection.count()}"
)

print(
    f"Enriched chunks: "
    f"{enriched_collection.count()}"
)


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

    passages = []

    for index, text in enumerate(
        result["documents"][0]
    ):

        metadata = result["metadatas"][0][index]

        passages.append({
            "rank": index + 1,
            "chunk_id": result["ids"][0][index],
            "text": text,
            "metadata": metadata,
            "source_group": metadata.get(
                "source_group",
                "gis_textbooks"
            ),
            "distance": result["distances"][0][index]
        })

    return {
        "query_latency_seconds": round(elapsed, 4),
        "passages": passages
    }


# Warm up both collections.

warmup_embedding = embedding_client.embed(
    ["Geographic information systems"]
)

retrieve(
    baseline_collection,
    warmup_embedding
)

retrieve(
    enriched_collection,
    warmup_embedding
)

results = []

for index, item in enumerate(QUESTIONS):

    question = item["question"]

    print("\n" + "=" * 65)
    print(f"{item['id']}: {question}")
    print("=" * 65)

    embedding = embedding_client.embed(
        [question]
    )

    # Alternate retrieval order.

    if index % 2 == 0:

        baseline = retrieve(
            baseline_collection,
            embedding
        )

        enriched = retrieve(
            enriched_collection,
            embedding
        )

    else:

        enriched = retrieve(
            enriched_collection,
            embedding
        )

        baseline = retrieve(
            baseline_collection,
            embedding
        )

    for label, result in [
        ("BASELINE", baseline),
        ("ENHANCED E", enriched)
    ]:

        print(f"\n{label}")

        print(
            f"Query latency: "
            f"{result['query_latency_seconds']} s"
        )

        for passage in result["passages"]:

            metadata = passage["metadata"]

            print("\n" + "-" * 50)

            print(
                f"Rank: {passage['rank']}"
            )

            print(
                f"Source: {metadata.get('title')}"
            )

            print(
                f"Source group: "
                f"{passage['source_group']}"
            )

            print(
                f"Section: "
                f"{metadata.get('section', 'N/A')}"
            )

            print(
                f"Distance: "
                f"{passage['distance']:.4f}"
            )

            print(f"\n{passage['text']}")

    results.append({
        **item,
        "baseline": baseline,
        "enhanced_e": enriched
    })


OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT_PATH.write_text(
    json.dumps(
        results,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print("\n" + "=" * 65)
print("PILOT COMPARISON COMPLETED")
print("=" * 65)

print(f"Questions: {len(results)}")

print(
    f"Total retrieved passages: "
    f"{len(results) * TOP_K * 2}"
)

print(f"Results saved to: {OUTPUT_PATH}")
