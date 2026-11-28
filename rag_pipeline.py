
from search_knowledge import search_knowledge
from llm_client import LLMClient


class RAGPipeline:

    def __init__(self):
        # Initialize the local language model
        self.llm = LLMClient()

    def answer(self, question, top_k=3):

        # Step 1: Retrieve relevant GIS knowledge
        results = search_knowledge(question, top_k)

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]

        # Step 2: Prepare context and source references
        context_parts = []
        sources = []

        for i, document in enumerate(documents):

            metadata = metadatas[i]

            source = (
                f"{metadata['title']} - "
                f"{metadata['author']}, "
                f"PDF page {metadata['page_number']}"
            )

            context_parts.append(
                f"[Source {i + 1}]\n"
                f"{source}\n"
                f"{document}"
            )

            sources.append(source)

        context = "\n\n".join(context_parts)

        # Step 3: Build the augmented prompt
        prompt = f"""
You are GeoAssist, a professional GIS knowledge assistant.

Answer the question using only the provided context.

Instructions:
- Provide a clear and concise GIS-specific answer.
- Do not invent facts or source references.
- Cite relevant sources using [Source 1], [Source 2], etc.
- If the context is insufficient, say so.
- Limit your answer to 120 words.

Context:
{context}

Question:
{question}

Answer:
"""

        # Step 4: Generate the answer
        answer = self.llm.generate(prompt)

        # Step 5: Return the answer and retrieved sources
        return {
            "answer": answer,
            "sources": sources
        }


# Test the complete RAG pipeline
if __name__ == "__main__":

    rag = RAGPipeline()

    question = (
        "What is the difference between "
        "raster and vector data?"
    )

    print("Question:", question)
    print("\nGenerating RAG answer...")

    result = rag.answer(question)

    print("\nAnswer:")
    print(result["answer"])

    print("\nRetrieved sources:")

    for i, source in enumerate(result["sources"], 1):
        print(f"[Source {i}] {source}")
