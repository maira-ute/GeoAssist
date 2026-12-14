from llm_client import LLMClient


class EvidenceExtractor:

    def __init__(self):
        self.llm = LLMClient()

    def extract(self, question, sources):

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
You are a GIS evidence extraction specialist.

Extract only evidence that directly helps
answer the question.

Rules:
- Address every concept or task in the question.
- Extract at most 6 short factual statements.
- Preserve technical distinctions and conditions.
- Use only facts supported by the context.
- Do not generalize examples into universal rules.
- Exclude background and unrelated information.
- Cite each fact using exactly [Source N].
- Do not include page numbers in citations.
- Identify essential missing evidence.
- Do not write the final answer.
- Keep the entire output under 150 words.

Output format:

EVIDENCE:
- Concise fact [Source N]

GAPS:
- Essential missing information, if any.

Context:
{context}

Question:
{question}

Output:
"""

        evidence = self.llm.generate(prompt)

        return evidence.strip()