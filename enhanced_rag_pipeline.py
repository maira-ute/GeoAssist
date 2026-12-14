import time

from evidence_extractor import EvidenceExtractor
from structured_answer_generator import StructuredAnswerGenerator
from answer_verifier import AnswerVerifier


class EnhancedRAGPipeline:

    def __init__(self):

        self.extractor = EvidenceExtractor()
        self.generator = StructuredAnswerGenerator()
        self.verifier = AnswerVerifier()

    def answer(self, question, sources):

        total_start = time.perf_counter()

        # Stage 1: Evidence extraction
        start = time.perf_counter()

        evidence = self.extractor.extract(
            question=question,
            sources=sources
        )

        extraction_time = time.perf_counter() - start

        # Stage 2: Structured answer generation
        start = time.perf_counter()

        draft_answer = self.generator.generate(
            question=question,
            sources=sources,
            evidence=evidence
        )

        generation_time = time.perf_counter() - start

        # Stage 3: Verification and correction
        start = time.perf_counter()

        final_answer = self.verifier.verify(
            question=question,
            sources=sources,
            draft_answer=draft_answer
        )

        verification_time = time.perf_counter() - start

        total_time = time.perf_counter() - total_start

        word_count = len(final_answer.split())

        return {
            "answer": final_answer,
            "draft_answer": draft_answer,
            "extracted_evidence": evidence,
            "source_chunk_ids": [
                source["chunk_id"]
                for source in sources
            ],
            "generation_latency_seconds": round(
                total_time, 4
            ),
            "stage_latencies": {
                "evidence_extraction": round(
                    extraction_time, 4
                ),
                "structured_generation": round(
                    generation_time, 4
                ),
                "answer_verification": round(
                    verification_time, 4
                )
            },
            "word_count": word_count,
            "within_word_limit": word_count <= 120
        }