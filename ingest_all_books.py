
import json
from pathlib import Path

import chromadb

from embeddings_client import EmbeddingsClient


# Configuration
DATASET_PATH = Path("data/processed/gis_all_chunks.json")
DATABASE_PATH = "data/chroma_db_expanded"
COLLECTION_NAME = "gis_knowledge"

BATCH_SIZE = 100


def ingest_all_books():

    # Load the prepared dataset
    print("Loading dataset...")

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        records = json.load(file)

    total_chunks = len(records)

    print("Total chunks:", total_chunks)

    # Initialize the expanded vector database
    print("\nInitializing ChromaDB...")

    client = chromadb.PersistentClient(
        path=DATABASE_PATH
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    # Initialize the embedding model
    print("\nLoading embedding model...")

    embeddings_client = EmbeddingsClient()

    # Process text chunks in batches
    print("\nGenerating embeddings and storing documents...")

    for start in range(0, total_chunks, BATCH_SIZE):

        end = min(start + BATCH_SIZE, total_chunks)

        batch = records[start:end]

        ids = [record["id"] for record in batch]

        documents = [
            record["text"] for record in batch
        ]

        metadatas = [
            record["metadata"] for record in batch
        ]

        # Generate embeddings for the current batch
        embeddings = embeddings_client.embed(documents)

        # Store documents, embeddings and metadata
        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        # Display processing progress
        progress = end / total_chunks * 100

        print(
            f"Processed {end}/{total_chunks} chunks "
            f"({progress:.1f}%)"
        )

    # Verify the final database
    print("\nIngestion completed!")
    print("Database path:", DATABASE_PATH)
    print("Collection:", COLLECTION_NAME)
    print("Stored documents:", collection.count())


if __name__ == "__main__":
    ingest_all_books()
