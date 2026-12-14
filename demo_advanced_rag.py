import time

from llm_client import LLMClient
from search_knowledge import search_knowledge
from evaluation.generate_enhanced_d_answers import build_prompt


def main():
    print("=" * 65)
    print("GEOASSIST - ADVANCED RAG")
    print("=" * 65)

    print("Model: Llama 3.2 3B")
    print("Retrieval: Semantic search")
    print("Baseline retrieval depth: 3")
    print("Enhanced retrieval depth: 8")
    print("Enhancement: Evidence-focused prompt")
    print("Type 'exit' to close the application.")

    llm = LLMClient()

    while True:
        question = input("\nYour GIS question: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        start = time.perf_counter()

        print("\nRetrieving relevant GIS knowledge...")

        results = search_knowledge(question, top_k=8)

        sources = []

        for i, (document, metadata) in enumerate(
            zip(
                results["documents"][0],
                results["metadatas"][0]
            ),
            start=1
        ):
            sources.append({
                "source_number": i,
                "text": document,
                "metadata": metadata
            })

        print(f"Retrieved passages: {len(sources)}")
        print("Generating enhanced answer...")

        prompt = build_prompt(question, sources)
        answer = llm.generate(prompt)

        elapsed = time.perf_counter() - start

        print("\n" + "=" * 65)
        print("ENHANCED ANSWER")
        print("=" * 65)

        print(answer)

        print("\nRETRIEVED SOURCES:")

        for source in sources:
            metadata = source["metadata"]

            print(
                f"[Source {source['source_number']}] "
                f"{metadata['title']} - "
                f"PDF page {metadata['page_number']}"
            )

        print(f"\nResponse time: {elapsed:.2f} seconds")
        print(f"Answer length: {len(answer.split())} words")


if __name__ == "__main__":
    main()