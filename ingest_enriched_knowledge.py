
import json
import time
from pathlib import Path
from collections import Counter

import chromadb

from embeddings_client import EmbeddingsClient


INPUT_PATH = Path(
    "data/processed/gis_enriched_chunks.json"
)

DB_PATH = "data/chroma_db_enriched"

COLLECTION_NAME = "gis_knowledge"

BATCH_SIZE = 100

EXPECTED_COUNT = 7007

EXPECTED_SOURCE_COUNTS = {
    "gis_textbooks": 6099,
    "qgis_documentation": 584,
    "arcgis_educational_notes": 324,
}


print("=" * 65)
print("ENRICHED KNOWLEDGE BASE INDEXING")
print("=" * 65)

start_time = time.perf_counter()


# Step 1: Load combined knowledge chunks

if not INPUT_PATH.exists():
    raise FileNotFoundError(INPUT_PATH)

chunks = json.loads(
    INPUT_PATH.read_text(encoding="utf-8")
)

if len(chunks) != EXPECTED_COUNT:
    raise ValueError(
        f"Expected {EXPECTED_COUNT} chunks, "
        f"found {len(chunks)}"
    )

source_counts = Counter(
    chunk["metadata"]["source_group"]
    for chunk in chunks
)

if dict(source_counts) != EXPECTED_SOURCE_COUNTS:
    raise ValueError(
        f"Unexpected source distribution: "
        f"{source_counts}"
    )

print(f"\nLoaded chunks: {len(chunks)}")

for source, count in source_counts.items():
    print(f"  {source}: {count}")


# Step 2: Initialize the existing embedding model

print("\nLoading embedding model...")

embedding_client = EmbeddingsClient()


# Step 3: Initialize separate ChromaDB database

print("\nInitializing enriched ChromaDB...")

client = chromadb.PersistentClient(
    path=DB_PATH
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)

existing_count = collection.count()

print(f"Database: {DB_PATH}")
print(f"Collection: {COLLECTION_NAME}")
print(f"Existing records: {existing_count}")


# Step 4: Generate embeddings and index chunks

total_batches = (
    len(chunks) + BATCH_SIZE - 1
) // BATCH_SIZE

print(f"\nTotal batches: {total_batches}")
print(f"Batch size: {BATCH_SIZE}")

for start in range(
    0,
    len(chunks),
    BATCH_SIZE
):

    batch = chunks[
        start:start + BATCH_SIZE
    ]

    ids = [
        chunk["id"]
        for chunk in batch
    ]

    documents = [
        chunk["text"]
        for chunk in batch
    ]

    metadatas = [
        chunk["metadata"]
        for chunk in batch
    ]

    embeddings = embedding_client.embed(
        documents
    )

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
    )

    batch_number = (
        start // BATCH_SIZE
    ) + 1

    processed = min(
        start + BATCH_SIZE,
        len(chunks)
    )

    progress = (
        processed / len(chunks) * 100
    )

    print(
        f"Batch {batch_number}/{total_batches} | "
        f"{processed}/{len(chunks)} chunks | "
        f"{progress:.2f}%"
    )


# Step 5: Validate indexed records

print("\nValidating enriched collection...")

indexed_count = collection.count()

if indexed_count != EXPECTED_COUNT:
    raise ValueError(
        f"Expected {EXPECTED_COUNT} indexed chunks, "
        f"found {indexed_count}"
    )

indexed_data = collection.get(
    include=["metadatas"]
)

expected_ids = {
    chunk["id"]
    for chunk in chunks
}

indexed_ids = set(
    indexed_data["ids"]
)

if indexed_ids != expected_ids:
    raise ValueError(
        "Indexed chunk IDs do not match input dataset"
    )

indexed_source_counts = Counter(
    metadata["source_group"]
    for metadata in indexed_data["metadatas"]
)

if (
    dict(indexed_source_counts)
    != EXPECTED_SOURCE_COUNTS
):
    raise ValueError(
        "Indexed source distribution does not match"
    )


# Step 6: Final report

elapsed = time.perf_counter() - start_time

print("\n" + "=" * 65)
print("ENRICHED INDEXING SUMMARY")
print("=" * 65)

print(f"Database: {DB_PATH}")
print(f"Collection: {COLLECTION_NAME}")

print(f"\nTotal indexed chunks: {indexed_count}")

for source, count in indexed_source_counts.items():
    print(f"  {source}: {count}")

print("\nChunk ID validation: PASSED")
print("Source distribution validation: PASSED")

print(
    f"Total execution time: "
    f"{elapsed:.2f} seconds"
)

print(
    f"Total execution time: "
    f"{elapsed / 60:.2f} minutes"
)

print("Original database: UNCHANGED")

print("\nENRICHED KNOWLEDGE INDEXING COMPLETED")
