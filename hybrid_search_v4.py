
from hybrid_search_v3 import HybridRetriever as HybridRetrieverV3
from hybrid_search_v2 import CANDIDATE_K, RRF_K
from query_rewriter import QueryRewriter


class HybridRetriever(HybridRetrieverV3):

    def __init__(self):
        super().__init__()

        print("Initializing query rewriter...")
        self.query_rewriter = QueryRewriter()
        self.last_rewritten_query = None

    def hybrid_search(self, question, top_k=3):

        # Step 1: Rewrite the original question
        rewritten_query = self.query_rewriter.rewrite(question)
        rewritten_query = rewritten_query.strip().strip('"').strip()

        if not rewritten_query:
            rewritten_query = question

        self.last_rewritten_query = rewritten_query

        candidate_k = max(CANDIDATE_K, top_k)

        # Step 2: Retrieve using the original question
        original_semantic = self.semantic_search(
            question,
            top_k=candidate_k,
        )

        original_keyword = self.keyword_search(
            question,
            top_k=candidate_k,
        )

        ranked_lists = [
            original_semantic,
            original_keyword,
        ]

        # Step 3: Retrieve using the rewritten query
        if rewritten_query.casefold() != question.strip().casefold():

            rewritten_semantic = self.semantic_search(
                rewritten_query,
                top_k=candidate_k,
            )

            rewritten_keyword = self.keyword_search(
                rewritten_query,
                top_k=candidate_k,
            )

            ranked_lists.extend([
                rewritten_semantic,
                rewritten_keyword,
            ])

        # Step 4: Combine candidate rankings
        fused_results = self.reciprocal_rank_fusion(
            ranked_lists,
            k=RRF_K,
        )

        if not fused_results:
            return []

        # Step 5: Rerank against the original question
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

    print("\nREWRITTEN QUERY")
    print(retriever.last_rewritten_query)

    print("\nHYBRID V4 RESULTS")
    print("=" * 70)

    for rank, result in enumerate(results, start=1):

        metadata = result["metadata"]

        print(f"\nRank: {rank}")
        print(f"Chunk ID: {result['id']}")
        print(f"Source: {metadata['title']}")
        print(f"PDF page: {metadata['page_number']}")
        print(f"RRF score: {result['rrf_score']:.6f}")
        print(
            f"Reranker score: "
            f"{result['reranker_score']:.6f}"
        )
        print(f"\n{result['text']}")
        print("-" * 70)


if __name__ == "__main__":
    main()
