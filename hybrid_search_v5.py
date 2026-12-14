
from hybrid_search_v3 import (
    HybridRetriever as HybridRetrieverV3,
)

from hybrid_search_v2 import CANDIDATE_K, RRF_K
from step_back_rewriter import StepBackRewriter


class HybridRetriever(HybridRetrieverV3):

    def __init__(self):

        super().__init__()

        print("Initializing Step-back query rewriter...")

        self.step_back_rewriter = StepBackRewriter()

        self.last_step_back_query = None

    def hybrid_search(self, question, top_k=3):

        # Generate Step-back query.
        step_back_query = self.step_back_rewriter.rewrite(
            question
        )

        self.last_step_back_query = step_back_query

        candidate_k = max(CANDIDATE_K, top_k)

        # Retrieve using the original question.
        original_semantic_ids = self.semantic_search(
            question,
            top_k=candidate_k,
        )

        original_keyword_ids = self.keyword_search(
            question,
            top_k=candidate_k,
        )

        ranked_lists = [
            original_semantic_ids,
            original_keyword_ids,
        ]

        # Retrieve using the Step-back query.
        if (
            step_back_query.strip().casefold()
            != question.strip().casefold()
        ):

            step_back_semantic_ids = self.semantic_search(
                step_back_query,
                top_k=candidate_k,
            )

            step_back_keyword_ids = self.keyword_search(
                step_back_query,
                top_k=candidate_k,
            )

            ranked_lists.extend([
                step_back_semantic_ids,
                step_back_keyword_ids,
            ])

        # Combine candidate rankings.
        fused_results = self.reciprocal_rank_fusion(
            ranked_lists,
            k=RRF_K,
        )

        if not fused_results:
            return []

        # Rerank against the original question.
        pairs = [
            (
                question,
                self.chunks_by_id[chunk_id]["text"],
            )
            for chunk_id, _ in fused_results
        ]

        reranker_scores = self.reranker.predict(
            pairs,
            batch_size=8,
            show_progress_bar=False,
        )

        reranked_results = []

        for (chunk_id, rrf_score), score in zip(
            fused_results,
            reranker_scores,
        ):

            chunk = self.chunks_by_id[chunk_id]

            reranked_results.append({
                "id": chunk_id,
                "text": chunk["text"],
                "metadata": chunk["metadata"],
                "rrf_score": float(rrf_score),
                "reranker_score": float(score),
            })

        # Sort by cross-encoder relevance score.
        reranked_results.sort(
            key=lambda item: (
                -item["reranker_score"],
                -item["rrf_score"],
                item["id"],
            )
        )

        return reranked_results[:top_k]


def main():

    retriever = HybridRetriever()

    question = (
        "How can I identify buildings located "
        "within 500 meters of a river?"
    )

    results = retriever.hybrid_search(
        question,
        top_k=3,
    )

    print("\nORIGINAL QUESTION")
    print(question)

    print("\nSTEP-BACK QUERY")
    print(retriever.last_step_back_query)

    print("\nHYBRID V5 RETRIEVAL RESULTS")
    print("=" * 70)

    for rank, result in enumerate(results, start=1):

        metadata = result["metadata"]

        print(f"\nResult {rank}")
        print("-" * 70)

        print(f"Chunk ID: {result['id']}")
        print(f"Title: {metadata['title']}")
        print(f"PDF page: {metadata['page_number']}")
        print(f"RRF score: {result['rrf_score']:.6f}")

        print(
            f"Reranker score: "
            f"{result['reranker_score']:.6f}"
        )

        print("\nPassage:")
        print(result["text"])


if __name__ == "__main__":
    main()
