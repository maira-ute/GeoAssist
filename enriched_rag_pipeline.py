
from llm_client import LLMClient
from search_enriched_knowledge import (
    search_enriched_knowledge
)


class EnrichedRAGPipeline:

    def __init__(self):
        self.llm = LLMClient()

    @staticmethod
    def format_source(metadata):

        title = metadata.get(
            "title", "Unknown source"
        )

        source_group = metadata.get(
            "source_group", "gis_textbooks"
        )

        if source_group == "gis_textbooks":

            author = metadata.get(
                "author", "Unknown author"
            )

            page = metadata.get(
                "page_number", "Unknown"
            )

            return (
                f"{title} - {author}, "
                f"PDF page {page}"
            )

        elif source_group == "qgis_documentation":

            section = metadata.get(
                "section", "Unknown section"
            )

            url = metadata.get(
                "source_url", ""
            )

            return (
                f"{title}, Section: {section}\n"
                f"Source type: Official QGIS documentation\n"
                f"URL: {url}"
            )

        elif source_group == "arcgis_educational_notes":

            section = metadata.get(
                "section", "Unknown section"
            )

            return (
                f"{title}, Section: {section}\n"
                f"Source type: AI-assisted educational notes\n"
                f"Review status: Not technically verified\n"
                f"Not official Esri documentation"
            )

        return title

    def answer(self, question, top_k=3):

        if not question.strip():
            raise ValueError(
                "Question must not be empty."
            )

        results = search_enriched_knowledge(
            question,
            top_k=top_k
        )

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]

        if not documents:
            return {
                "answer": (
                    "No relevant knowledge passages "
                    "were retrieved."
                ),
                "sources": []
            }

        context_parts = []
        sources = []

        for i, (document, metadata) in enumerate(
            zip(documents, metadatas),
            start=1
        ):

            source_reference = self.format_source(
                metadata
            )

            context_parts.append(
                f"[Source {i}]\n"
                f"{source_reference}\n"
                f"{document}"
            )

            sources.append(
                f"[Source {i}] {source_reference}"
            )

        context = "\n\n".join(context_parts)

        prompt = f"""You are GeoAssist, a professional GIS knowledge assistant.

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

Answer:"""

        answer = self.llm.generate(prompt)

        return {
            "answer": answer,
            "sources": sources
        }


if __name__ == "__main__":

    import time

    print("=" * 65)
    print("GEOASSIST - ENRICHED RAG PIPELINE")
    print("=" * 65)

    rag = EnrichedRAGPipeline()

    question = (
        "What is the difference between hosted "
        "and referenced feature layers "
        "in ArcGIS Enterprise?"
    )

    print(f"\nQuestion:\n{question}")

    start = time.perf_counter()

    result = rag.answer(question)

    elapsed = time.perf_counter() - start

    print("\nANSWER")
    print("-" * 65)
    print(result["answer"])

    print("\nSOURCES")
    print("-" * 65)

    for source in result["sources"]:
        print(source)
        print()

    print(f"Response time: {elapsed:.2f} seconds")

    print("\nENRICHED RAG PIPELINE TEST COMPLETED")
