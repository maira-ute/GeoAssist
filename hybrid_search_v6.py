
from hybrid_search_v5 import (
    HybridRetriever as HybridRetrieverV5,
)

from hybrid_search_v2 import CANDIDATE_K, RRF_K


ORIGINAL_WEIGHT = 0.6
STEP_BACK_WEIGHT = 0.4


class HybridRetriever(HybridRetrieverV5):

    def __init__(self):

        super().__init__()

        print("Initializing dual-query reranking...")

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

        distinct_query = (
            step_back_query.strip().casefold()
            != question.strip().casefold()
        )

        # Retrieve using the Step-back query.
        if distinct_query:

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

        # Combine retrieval rankings.
        fused_results = self.reciprocal_rank_fusion(
            ranked_lists,
            k=RRF_K,
        )

        if not fused_results:
            return []

        candidate_ids = [
            chunk_id
            for chunk_id, _ in fused_results
        ]

        retrieval_scores = dict(fused_results)

        # Score passages against the original question.
        original_pairs = [
            (
                question,
                self.chunks_by_id[chunk_id]["text"],
            )
            for chunk_id in candidate_ids
        ]

        original_scores = self.reranker.predict(
            original_pairs,
            batch_size=8,
            show_progress_bar=False,
        )

        original_score_map = {
            chunk_id: float(score)
            for chunk_id, score in zip(
                candidate_ids,
                original_scores,
            )
        }

        # Score passages against the Step-back query.
        if distinct_query:

            step_back_pairs = [
                (
                    step_back_query,
                    self.chunks_by_id[chunk_id]["text"],
                )
                for chunk_id in candidate_ids
            ]

            step_back_scores = self.reranker.predict(
                step_back_pairs,
                batch_size=8,
                show_progress_bar=False,
            )

            step_back_score_map = {
                chunk_id: float(score)
                for chunk_id, score in zip(
                    candidate_ids,
                    step_back_scores,
                )
            }

        else:

            step_back_score_map = original_score_map.copy()

        # Rank candidates independently for each query.
        original_ranking = sorted(
            candidate_ids,
            key=lambda chunk_id: (
                -original_score_map[chunk_id],
                -retrieval_scores[chunk_id],
                chunk_id,
            ),
        )

        step_back_ranking = sorted(
            candidate_ids,
            key=lambda chunk_id: (
                -step_back_score_map[chunk_id],
                -retrieval_scores[chunk_id],
                chunk_id,
            ),
        )

        original_ranks = {
            chunk_id: rank
            for rank, chunk_id in enumerate(
                original_ranking,
                start=1,
            )
        }

        step_back_ranks = {
            chunk_id: rank
            for rank, chunk_id in enumerate(
                step_back_ranking,
                start=1,
            )
        }

        # Combine both rankings using weighted RRF.
        reranked_results = []

        for chunk_id in candidate_ids:

            original_rank = original_ranks[chunk_id]
            step_back_rank = step_back_ranks[chunk_id]

            combined_score = (
                ORIGINAL_WEIGHT / (RRF_K + original_rank)
                + STEP_BACK_WEIGHT / (RRF_K + step_back_rank)
            )

            chunk = self.chunks_by_id[chunk_id]

            reranked_results.append({
                "id": chunk_id,
                "text": chunk["text"],
                "metadata": chunk["metadata"],
                "rrf_score": retrieval_scores[chunk_id],
                "original_score": original_score_map[chunk_id],
                "step_back_score": step_back_score_map[chunk_id],
                "original_rank": original_rank,
                "step_back_rank": step_back_rank,
                "combined_score": combined_score,
            })

        # Sort by combined relevance ranking.
        reranked_results.sort(
            key=lambda item: (
                -item["combined_score"],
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

    print("\nHYBRID V6 RETRIEVAL RESULTS")
    print("=" * 70)

    for rank, result in enumerate(results, start=1):

        metadata = result["metadata"]

        print(f"\nResult {rank}")
        print("-" * 70)

        print(f"Chunk ID: {result['id']}")
        print(f"Title: {metadata['title']}")
        print(f"PDF page: {metadata['page_number']}")

        print(
            f"Original query score: "
            f"{result['original_score']:.6f}"
        )

        print(
            f"Step-back query score: "
            f"{result['step_back_score']:.6f}"
        )

        print(
            f"Original query rank: "
            f"{result['original_rank']}"
        )

        print(
            f"Step-back query rank: "
            f"{result['step_back_rank']}"
        )

        print(
            f"Combined score: "
            f"{result['combined_score']:.6f}"
        )

        print("\nPassage:")
        print(result["text"])


if __name__ == "__main__":
    main()
