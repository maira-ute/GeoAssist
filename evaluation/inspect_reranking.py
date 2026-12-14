
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

from hybrid_search_v3 import HybridRetriever
from hybrid_search_v2 import CANDIDATE_K, RRF_K


def main():

    question = (
        "How can I identify buildings located "
        "within 500 meters of a river?"
    )

    print("\nCROSS-ENCODER RERANKING DIAGNOSTICS")
    print("=" * 65)
    print(f"\nQuestion: {question}")

    retriever = HybridRetriever()

    # Retrieve semantic and BM25 candidates
    semantic_ids = retriever.semantic_search(
        question,
        top_k=CANDIDATE_K
    )

    keyword_ids = retriever.keyword_search(
        question,
        top_k=CANDIDATE_K
    )

    # Combine candidates using RRF
    fused_results = retriever.reciprocal_rank_fusion(
        [semantic_ids, keyword_ids],
        k=RRF_K
    )

    # Prepare question-passage pairs
    pairs = [
        (
            question,
            retriever.chunks_by_id[chunk_id]["text"]
        )
        for chunk_id, _ in fused_results
    ]

    # Calculate cross-encoder scores
    scores = retriever.reranker.predict(
        pairs,
        batch_size=8,
        show_progress_bar=False
    )

    results = []

    for rrf_rank, ((chunk_id, rrf_score), score) in enumerate(
        zip(fused_results, scores),
        start=1
    ):

        chunk = retriever.chunks_by_id[chunk_id]

        semantic_rank = (
            semantic_ids.index(chunk_id) + 1
            if chunk_id in semantic_ids
            else None
        )

        keyword_rank = (
            keyword_ids.index(chunk_id) + 1
            if chunk_id in keyword_ids
            else None
        )

        results.append({
            "id": chunk_id,
            "semantic_rank": semantic_rank,
            "keyword_rank": keyword_rank,
            "rrf_rank": rrf_rank,
            "rrf_score": float(rrf_score),
            "reranker_score": float(score),
            "metadata": chunk["metadata"],
            "text": chunk["text"]
        })

    results.sort(
        key=lambda item: (
            -item["reranker_score"],
            -item["rrf_score"],
            item["id"]
        )
    )

    print("\nCANDIDATE POOL SUMMARY")
    print("=" * 65)

    print(f"Semantic candidates: {len(semantic_ids)}")
    print(f"BM25 candidates: {len(keyword_ids)}")
    print(f"Unique candidates: {len(results)}")

    print("\nRANKING COMPARISON")
    print("=" * 65)

    print(
        f"{'New':<6}"
        f"{'RRF':<6}"
        f"{'Semantic':<10}"
        f"{'BM25':<8}"
        f"{'Score':<12}"
        f"{'Chunk ID'}"
    )

    for rank, result in enumerate(results, start=1):

        semantic_rank = result["semantic_rank"] or "-"
        keyword_rank = result["keyword_rank"] or "-"

        print(
            f"{rank:<6}"
            f"{result['rrf_rank']:<6}"
            f"{semantic_rank:<10}"
            f"{keyword_rank:<8}"
            f"{result['reranker_score']:<12.4f}"
            f"{result['id']}"
        )

    print("\nFULL CANDIDATE PASSAGES")
    print("=" * 65)

    for rank, result in enumerate(results, start=1):

        metadata = result["metadata"]

        print(f"\nCANDIDATE {rank}")
        print("-" * 65)

        print(f"Chunk ID: {result['id']}")
        print(f"Title: {metadata['title']}")
        print(f"Page: {metadata['page_number']}")
        print(f"Original RRF rank: {result['rrf_rank']}")
        print(f"Semantic rank: {result['semantic_rank']}")
        print(f"BM25 rank: {result['keyword_rank']}")
        print(
            f"Reranker score: "
            f"{result['reranker_score']:.6f}"
        )

        print(f"\n{result['text']}")


if __name__ == "__main__":
    main()
