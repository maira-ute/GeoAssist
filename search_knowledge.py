
import chromadb

from embeddings_client import EmbeddingsClient


# Database settings
DATABASE_PATH = "data/chroma_db_expanded"
COLLECTION_NAME = "gis_knowledge"


def search_knowledge(question, top_k=3):

    # Connect to the local vector database
    client = chromadb.PersistentClient(
        path=DATABASE_PATH
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    # Initialize the embeddings client
    embeddings_client = EmbeddingsClient()

    # Convert the question into an embedding
    question_embedding = embeddings_client.embed(
        [question]
    )

    # Retrieve the most relevant text chunks
    results = collection.query(
        query_embeddings=question_embedding,
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    return results


if __name__ == "__main__":

    question = "What is the difference between raster and vector data?"

    print("Question:", question)
    print("\nSearching GIS knowledge base...")

    results = search_knowledge(question)

    # Display the retrieved passages
    for i, document in enumerate(results["documents"][0]):

        metadata = results["metadatas"][0][i]
        distance = results["distances"][0][i]

        print(f"\n--- Result {i + 1} ---")
        print("Source:", metadata["title"])
        print("Author:", metadata["author"])
        print("PDF page:", metadata["page_number"])
        print("Distance:", round(distance, 4))
        print("Text:", document)
