import json
import re
import random
import sys
from pathlib import Path

import chromadb
from rank_bm25 import BM25Okapi


# Project paths
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from embeddings_client import EmbeddingsClient


QUESTIONS_PATH = ROOT / "evaluation" / "questions.json"
CHUNKS_PATH = ROOT / "data" / "processed" / "gis_all_chunks.json"
OUTPUT_PATH = ROOT / "evaluation" / "candidates.local.json"

# Use the same database connection as search_knowledge.py
DATABASE_PATH = "data/chroma_db_expanded"
COLLECTION_NAME = "gis_knowledge"

TOP_K = 10


def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


def main():

    # Load evaluation questions
    with open(QUESTIONS_PATH, encoding="utf-8") as file:
        questions = json.load(file)

    # Load GIS textbook chunks
    with open(CHUNKS_PATH, encoding="utf-8") as file:
        chunks = json.load(file)

    chunks_by_id = {
        chunk["id"]: chunk for chunk in chunks
    }

    print(f"Loaded {len(questions)} questions")
    print(f"Loaded {len(chunks)} chunks")

    # Prepare BM25 search
    print("Building BM25 index...")

    tokenized_chunks = [
        tokenize(chunk["text"]) for chunk in chunks
    ]

    bm25 = BM25Okapi(tokenized_chunks)

    # Prepare semantic search
    print("Loading semantic search model...")

    client = chromadb.PersistentClient(path=DATABASE_PATH)

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    embeddings_client = EmbeddingsClient()

    all_candidates = []

    for question in questions:

        query = question["question"]

        # Semantic search
        embedding = embeddings_client.embed([query])

        semantic_results = collection.query(
            query_embeddings=embedding,
            n_results=TOP_K,
            include=["distances"]
        )

        semantic_ids = semantic_results["ids"][0]

        # BM25 search
        scores = bm25.get_scores(tokenize(query))

        ranked_indices = scores.argsort()[::-1]

        bm25_ids = [
            chunks[i]["id"]
            for i in ranked_indices
            if scores[i] > 0
        ][:TOP_K]

        # Combine results and remove duplicates
        candidate_ids = sorted(
            set(semantic_ids + bm25_ids)
        )

        # Hide original ranking during manual validation
        random.Random(42).shuffle(candidate_ids)

        candidates = []

        for chunk_id in candidate_ids:

            chunk = chunks_by_id[chunk_id]

            candidates.append({
                "chunk_id": chunk_id,
                "title": chunk["metadata"]["title"],
                "page_number": chunk["metadata"]["page_number"],
                "text": chunk["text"],
                "relevant": None
            })

        all_candidates.append({
            "id": question["id"],
            "category": question["category"],
            "question": query,
            "candidates": candidates
        })

        print(
            f"{question['id']}: "
            f"{len(candidates)} candidate passages"
        )

    # Save candidate passages locally
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            all_candidates,
            file,
            indent=2,
            ensure_ascii=False
        )

    total = sum(
        len(item["candidates"])
        for item in all_candidates
    )

    print("\nCandidate collection completed.")
    print(f"Total candidate passages: {total}")
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
