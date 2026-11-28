
from sentence_transformers import SentenceTransformer


class EmbeddingsClient:
    def __init__(self):
        # Load the local embedding model
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def embed(self, texts):
        # Convert text into numerical vectors
        return self.model.encode(
            texts,
            normalize_embeddings=True
        ).tolist()


# Test the embeddings client
if __name__ == "__main__":
    client = EmbeddingsClient()

    sample_text = [
        "Buffer analysis creates zones around geographic features.",
        "Map projections transform the Earth's surface onto a flat map."
    ]

    embeddings = client.embed(sample_text)

    print("Embeddings client initialized successfully!")
    print("Number of embeddings:", len(embeddings))
    print("Vector dimensions:", len(embeddings[0]))
    print("First 5 values:", embeddings[0][:5])
