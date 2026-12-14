
import json
import re
from pathlib import Path

import chromadb
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from embeddings_client import EmbeddingsClient
from search_knowledge import DATABASE_PATH, COLLECTION_NAME


ROOT = Path(__file__).resolve().parent
CHUNKS_PATH = ROOT / "data" / "processed" / "gis_all_chunks.json"

CANDIDATE_K = 10
RRF_K = 60

STOPWORDS = ENGLISH_STOP_WORDS


def tokenize(text):
    tokens = re.findall(r"\b\w+\b", text.lower())

    return [
        token for token in tokens
        if token not in STOPWORDS
    ]


class HybridRetriever:

    def __init__(self):
        print("Loading knowledge base...")

        with open(CHUNKS_PATH, encoding="utf-8") as file:
            self.chunks = json.load(file)

        self.chunks_by_id = {
            chunk["id"]: chunk
            for chunk in self.chunks
        }

        print("Building BM25 index with stopword removal...")

        tokenized_chunks = [
            tokenize(chunk["text"])
            for chunk in self.chunks
        ]

        self.bm25 = BM25Okapi(tokenized_chunks)

        print("Connecting to ChromaDB...")

        self.client = chromadb.PersistentClient(
            path=DATABASE_PATH
        )

        self.collection = self.client.get_collection(
            name=COLLECTION_NAME
        )

        print("Loading embedding model...")

        self.embeddings_client = EmbeddingsClient()

    def semantic_search(self, question, top_k=3):
        embedding = self.embeddings_client.embed(
            [question]
        )

        results = self.collection.query(
            query_embeddings=embedding,
            n_results=top_k,
            include=["distances"]
        )

        return results["ids"][0]

    def keyword_search(self, question, top_k=10):
        tokens = tokenize(question)

        if not tokens:
            return []

        scores = self.bm25.get_scores(tokens)

        ranked_indices = scores.argsort()[::-1]

        return [
            self.chunks[i]["id"]
            for i in ranked_indices
            if scores[i] > 0
        ][:top_k]

    def reciprocal_rank_fusion(
        self, ranked_lists, k=RRF_K
    ):
        scores = {}

        for ranked_list in ranked_lists:
            for rank, chunk_id in enumerate(
                ranked_list, start=1
            ):
                scores[chunk_id] = (
                    scores.get(chunk_id, 0)
                    + 1 / (k + rank)
                )

        return sorted(
            scores.items(),
            key=lambda item: (-item[1], item[0])
        )

    def hybrid_search(self, question, top_k=3):
        semantic_ids = self.semantic_search(
            question,
            top_k=max(CANDIDATE_K, top_k)
        )

        keyword_ids = self.keyword_search(
            question,
            top_k=max(CANDIDATE_K, top_k)
        )

        fused_results = self.reciprocal_rank_fusion(
            [semantic_ids, keyword_ids]
        )

        results = []

        for chunk_id, score in fused_results[:top_k]:
            chunk = self.chunks_by_id[chunk_id]

            results.append({
                "id": chunk_id,
                "text": chunk["text"],
                "metadata": chunk["metadata"],
                "rrf_score": score
            })

        return results


def main():
    question = (
        "What is the difference between "
        "raster and vector data?"
    )

    print("\nHYBRID SEARCH V2 — STOPWORD REMOVAL")
    print("=" * 60)

    print(f"\nQuestion: {question}")

    print("\nOriginal tokens:")
    print(re.findall(r"\b\w+\b", question.lower()))

    print("\nTokens after stopword removal:")
    print(tokenize(question))

    retriever = HybridRetriever()

    results = retriever.hybrid_search(
        question, top_k=3
    )

    for rank, result in enumerate(results, start=1):
        metadata = result["metadata"]

        print(f"\nRESULT {rank}")
        print("-" * 60)
        print(f"Chunk ID: {result['id']}")
        print(f"Title: {metadata['title']}")
        print(f"Page: {metadata['page_number']}")
        print(f"RRF score: {result['rrf_score']:.6f}")
        print(f"\n{result['text']}")


if __name__ == "__main__":
    main()
