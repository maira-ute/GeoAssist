
from sentence_transformers import CrossEncoder

from hybrid_search_v2 import (
    HybridRetriever as HybridRetrieverV2,
    CANDIDATE_K,
    RRF_K
)


RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L6-v2"


class HybridRetriever(HybridRetrieverV2):

    def __init__(self):
        super().__init__()

        print("Loading cross-encoder reranker...")

        self.reranker = CrossEncoder(
            RERANKER_MODEL,
            device="cpu"
        )

    def hybrid_search(self, question, top_k=3):

        # Step 1: Semantic retrieval
        semantic_ids = self.semantic_search(
            question,
            top_k=max(CANDIDATE_K, top_k)
        )

        # Step 2: BM25 retrieval with stopword removal
        keyword_ids = self.keyword_search(
            question,
            top_k=max(CANDIDATE_K, top_k)
        )

        # Step 3: Combine retrieval rankings
        fused_results = self.reciprocal_rank_fusion(
            [semantic_ids, keyword_ids],
            k=RRF_K
        )

        if not fused_results:
            return []

        # Step 4: Prepare question-passage pairs
        pairs = []

        for chunk_id, rrf_score in fused_results:
            chunk = self.chunks_by_id[chunk_id]

            pairs.append(
                (question, chunk["text"])
            )

        # Step 5: Calculate cross-encoder scores
        reranker_scores = self.reranker.predict(
            pairs,
            batch_size=8,
            show_progress_bar=False
        )

        # Step 6: Build reranked results
        reranked_results = []

        for (chunk_id, rrf_score), score in zip(
            fused_results,
            reranker_scores
        ):
            chunk = self.chunks_by_id[chunk_id]

            reranked_results.append({
                "id": chunk_id,
                "text": chunk["text"],
                "metadata": chunk["metadata"],
                "rrf_score": float(rrf_score),
                "reranker_score": float(score)
            })

        # Step 7: Sort by cross-encoder relevance
        reranked_results.sort(
            key=lambda item: (
                -item["reranker_score"],
                -item["rrf_score"],
                item["id"]
            )
        )

        # Step 8: Return final top-k passages
        return reranked_results[:top_k]


def main():

    question = (
        "How can I identify buildings located "
        "within 500 meters of a river?"
    )

    print("\nHYBRID SEARCH V3 — CROSS-ENCODER RERANKING")
    print("=" * 60)

    print(f"\nQuestion: {question}")
    print(f"Reranker: {RERANKER_MODEL}")

    retriever = HybridRetriever()

    results = retriever.hybrid_search(
        question,
        top_k=3
    )

    for index, result in enumerate(results, start=1):

        metadata = result["metadata"]

        print(f"\nRESULT {index}")
        print("-" * 60)

        print(f"Chunk ID: {result['id']}")
        print(f"Title: {metadata['title']}")
        print(f"Page: {metadata['page_number']}")
        print(f"RRF score: {result['rrf_score']:.6f}")
        print(
            f"Reranker score: "
            f"{result['reranker_score']:.6f}"
        )

        print(f"\n{result['text']}")


if __name__ == "__main__":
    main()
