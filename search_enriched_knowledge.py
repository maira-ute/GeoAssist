
import chromadb

from embeddings_client import EmbeddingsClient


DB_PATH = "data/chroma_db_enriched"

COLLECTION_NAME = "gis_knowledge"


def search_enriched_knowledge(question, top_k=3):

    if not question.strip():
        raise ValueError("Question cannot be empty")

    if top_k < 1:
        raise ValueError("top_k must be positive")

    client = chromadb.PersistentClient(
        path=DB_PATH
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    embedding_client = EmbeddingsClient()

    question_embedding = embedding_client.embed(
        [question]
    )

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=top_k,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    return results


if __name__ == "__main__":

    question = (
        "What is the difference between hosted "
        "and referenced feature layers in "
        "ArcGIS Enterprise?"
    )

    print("=" * 65)
    print("ENRICHED KNOWLEDGE RETRIEVAL TEST")
    print("=" * 65)

    print(f"\nQuestion: {question}")

    results = search_enriched_knowledge(
        question,
        top_k=3
    )

    for index, document in enumerate(
        results["documents"][0]
    ):

        metadata = results["metadatas"][0][index]

        distance = results["distances"][0][index]

        chunk_id = results["ids"][0][index]

        print("\n" + "-" * 65)

        print(f"RESULT {index + 1}")
        print(f"Chunk ID: {chunk_id}")

        print(
            f"Title: "
            f"{metadata.get('title', 'Unknown')}"
        )

        print(
            f"Source group: "
            f"{metadata.get('source_group', 'Unknown')}"
        )

        print(
            f"Section: "
            f"{metadata.get('section', 'N/A')}"
        )

        print(
            f"Review status: "
            f"{metadata.get('review_status', 'Not specified')}"
        )

        print(f"Distance: {distance:.4f}")

        print(f"\nContent:\n{document}")

    print("\nRETRIEVAL TEST COMPLETED")
