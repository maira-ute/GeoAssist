from llm_client import LLMClient


class StructuredAnswerGenerator:

    def __init__(self):
        self.llm = LLMClient()

    def generate(self, question, sources, evidence):

        context_parts = []

        for source in sources:

            number = source["source_number"]
            metadata = source["metadata"]
            text = source["text"]

            context_parts.append(
                f"[Source {number}]\n"
                f"{metadata['title']} - "
                f"{metadata['author']}, "
                f"PDF page {metadata['page_number']}\n"
                f"{text}"
            )

        context = "\n\n".join(context_parts)

        prompt = f"""
You are GeoAssist, a GIS knowledge assistant.

Answer the question directly in 60-100 words.

Rules:
- Address all parts of the question.
- Use only the original context as evidence.
- Extracted notes may contain errors.
- Preserve technical conditions and distinctions.
- Cite each fact using [Source N].
- Do not invent information.
- State important gaps in the context.
- Do not repeat information.
- Do not add unrequested practical steps.
- Do not add an introduction or conclusion.
- Never exceed 120 words.

Original context:
{context}

Extracted notes:
{evidence}

Question:
{question}

Concise answer:
"""

        answer = self.llm.generate(prompt)

        return answer.strip()