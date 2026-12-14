import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hybrid_search import HybridRetriever


def main():

    retriever = HybridRetriever()

    question = (
        "What is the difference between "
        "raster and vector data?"
    )

    semantic_ids = retriever.semantic_search(
        question,
        top_k=10
    )

    keyword_ids = retriever.keyword_search(
        question,
        top_k=10
    )

    fused_results = retriever.reciprocal_rank_fusion(
        [semantic_ids, keyword_ids]
    )

    print(f"\nQuestion: {question}")

    print("\n--- SEMANTIC SEARCH ---")

    for rank, chunk_id in enumerate(
        semantic_ids, start=1
    ):
        print(f"{rank}. {chunk_id}")

    print("\n--- BM25 SEARCH ---")

    for rank, chunk_id in enumerate(
        keyword_ids, start=1
    ):
        print(f"{rank}. {chunk_id}")

    print("\n--- RRF COMBINED RANKING ---")

    for rank, (chunk_id, score) in enumerate(
        fused_results, start=1
    ):

        semantic_rank = (
            semantic_ids.index(chunk_id) + 1
            if chunk_id in semantic_ids
            else "-"
        )

        keyword_rank = (
            keyword_ids.index(chunk_id) + 1
            if chunk_id in keyword_ids
            else "-"
        )

        print(
            f"{rank}. {chunk_id} | "
            f"Semantic rank: {semantic_rank} | "
            f"BM25 rank: {keyword_rank} | "
            f"RRF: {score:.6f}"
        )


if __name__ == "__main__":
    main()
