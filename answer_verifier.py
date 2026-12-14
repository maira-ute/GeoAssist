from llm_client import LLMClient


class AnswerVerifier:

    def __init__(self):
        self.llm = LLMClient()

    def verify(self, question, sources, draft_answer):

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
You are a GIS fact-checking editor.

Make minimal corrections to the draft answer
using the original sources.

Rules:
- Keep correct and relevant information.
- Correct claims that contradict the sources.
- Remove unsupported claims.
- Preserve conditions and exceptions.
- Preserve correct citations.
- Correct missing or incorrect citations.
- Add relevant missing facts only if supported.
- Every factual statement must have a citation.
- Use citations in the format [Source N].
- If evidence is insufficient, say so.
- Do not add general knowledge.
- Return only the edited answer.
- Maximum 120 words.

Original sources:
{context}

Question:
{question}

Draft:
{draft_answer}

Edited answer with citations:
"""

        answer = self.llm.generate(prompt)

        return answer.strip()