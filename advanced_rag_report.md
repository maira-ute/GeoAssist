# GeoAssist — Advanced RAG Research Report

**Project:** GeoAssist GIS Knowledge Assistant
**Repository:** [GeoAssist — advanced-rag](https://github.com/maira-ute/GeoAssist/tree/advanced-rag)

## 1. Objective and success criteria

GeoAssist is a local retrieval-augmented generation (RAG) assistant for GIS concepts and practical workflows. The objective of this research was to improve the relevance of retrieved evidence and the quality of generated answers, particularly for GIS professionals working with software-specific questions.

The target was a relative improvement of at least 30% in a meaningful evaluation metric, exceeding observed normal fluctuations. Retrieval Precision@3 and MRR@3 were selected as the primary and secondary retrieval metrics. Answer completeness and citation correctness were selected for the separate answer-generation experiment.

The research investigated three complementary approaches: retrieval optimization, answer-generation optimization, and knowledge base enrichment.

## 2. Baseline system

| Component | Configuration |
|---|---|
| Knowledge base | Seven GIS textbooks, 2,288 PDF pages |
| Preprocessing | Page-bound text extraction, 150-word chunks, 30-word overlap |
| Indexed passages | 6,099 |
| Embeddings | all-MiniLM-L6-v2, normalized, 384 dimensions |
| Vector database | ChromaDB |
| Retrieval | Semantic similarity, top 3 |
| Generation | Llama 3.2 3B through Ollama |
| Generation settings | Temperature 0.2, maximum 256 generated tokens |
| Interface | Streamlit |

The baseline retrieves three passages and generates a concise answer using the supplied context, with source citations and an instruction to acknowledge insufficient evidence. It operates locally after dependencies and models are installed.

The main limitations were irrelevant retrieved passages, incomplete answers, inaccurate citations, and limited coverage of contemporary software-specific workflows.

## 3. Evaluation methodology

### Metrics

- **Precision@3:** relevant passages among the three retrieved passages, divided by three and averaged across questions.
- **MRR@3:** mean reciprocal rank of the first relevant passage; zero if none is retrieved.
- **Evidence availability:** proportion of questions with at least one relevant retrieved passage.
- **Answer completeness:** correctly covered expected answer elements divided by all expected elements.
- **Citation correctness:** supported claim–source associations divided by evaluated associations, with a penalty for factual answers containing no citations.
- **Supporting metrics:** unsupported claim rate, citation coverage, response latency, word-limit compliance and retrieval stability.

Relative improvement is calculated as `(enhanced - baseline) / baseline × 100%` for higher-is-better metrics. Absolute differences are reported in percentage points (pp).

### Experimental datasets

| Experiment | Questions | Evaluation design |
|---|---:|---|
| Retrieval optimization | 50 | 18 development, 32 held-out |
| Answer generation | 20 | 8 development, 12 held-out; four expected elements per question |
| Knowledge enrichment | 30 | Separate software-oriented benchmark following a five-question pilot |

Retrieval candidates were pooled across compared systems and deduplicated by question and passage ID. Binary relevance labels were assigned using passage content rather than keyword overlap alone. Automated scripts calculate metrics from these labels. Final comparisons use three repeated runs where indicated, with identical questions and retrieval depth within each comparison.

AI-assisted labeling reduced manual effort but introduced evaluation uncertainty. Repeated retrieval measures ranking stability, not the reliability of relevance judgments. The enrichment benchmark is separate from earlier datasets but was designed around the expanded knowledge scope; it is not an externally independent benchmark.

## 4. Retrieval optimization

### Annotation pilot

An initial candidate pool contained 874 question–passage pairs. A five-question pilot with 78 labeled pairs evaluated local LLM-assisted relevance annotation.

| Annotation method | Agreement | F1 |
|---|---:|---:|
| Zero-shot | 78.21% | 80.90% |
| Few-shot | 71.79% | 76.60% |

Few-shot prompting did not improve agreement. Subsequent evaluation focused on passages actually retrieved by the compared systems, reducing the initial annotation pool to 217 pairs before additional variants were introduced.

### Development experiments

| Variant | Change and rationale | Precision@3 | MRR@3 |
|---|---|---:|---:|
| Baseline | Dense semantic retrieval | 74.07% | 80.56% |
| V1 | BM25 + semantic retrieval using reciprocal rank fusion (RRF) to combine lexical and semantic evidence | 77.78% | 91.67% |
| V2 | Remove English stop words from BM25 queries and documents to reduce lexical noise | 81.48% | 88.89% |
| V3 | Cross-encoder reranking to improve question–passage matching | 81.48% | 91.67% |
| V4 | LLM query rewriting to introduce technical synonyms | 81.48% | 91.67% |
| V5 | Step-back query generation to retrieve underlying GIS methods | 83.33% | 94.44% |
| V6 | Weighted fusion of original-query and step-back reranker rankings | 83.33% | 94.44% |

Hybrid retrieval used semantic and BM25 candidate lists of depth 10 and RRF with k=60. Reranking used `cross-encoder/ms-marco-MiniLM-L6-v2`. V5 combined original and step-back queries before reranking against the original question. V6 added a second reranking pass with weights 0.6 and 0.4.

V5 was selected before held-out evaluation because V6 did not improve aggregate development scores. V5 improved development Precision@3 by 12.50% and MRR@3 by 17.24% relative to baseline. Three development runs produced identical rankings and scores. Mean retrieval latency increased from 0.0133 to 3.6882 seconds.

### Held-out results

| Metric | Baseline | V5 | Relative change |
|---|---:|---:|---:|
| Precision@3 | 88.54% | 89.58% | +1.18% |
| MRR@3 | 95.31% | 93.75% | −1.64% |
| Mean retrieval latency | 0.0148 s | 3.1553 s | Increased |

The 32 held-out questions were evaluated three times (192 retrieval operations). Rankings were stable across runs. Five questions improved in precision, 23 were unchanged and four degraded.

**Conclusion:** Retrieval optimization did not meet the 30% target. The high baseline scores also imposed mathematical ceilings of 12.94% and 4.92% relative improvement for precision and MRR respectively. V5's latency cost was not justified by the held-out gains. No further tuning was performed on this held-out set.

## 5. Answer-generation optimization

A separate experiment investigated whether the generator could use retrieved evidence more effectively. All variants used the same local LLM. A and B retained the original top-three evidence; C and D increased retrieval depth to eight. Expected answer elements were used for evaluation only, not supplied to the generator.

| Variant | Modification | Completeness | Citation correctness | Unsupported claims | Mean generation time |
|---|---|---:|---:|---:|---:|
| Baseline | Original single-stage prompt | 41.67% | 40.91% | 22.83% | 20.71 s |
| A | Evidence extraction and structured generation | 45.83% | 39.33% | 22.78% | 45.34 s |
| B | A plus answer verification | 45.83% | 44.86% | 25.58% | 62.90 s |
| C | Original prompt, top-eight context | 51.04% | 37.78% | 29.82% | 37.96 s |
| D | Top-eight context and concise evidence-focused prompt | 56.25% | 34.27% | 20.24% | 26.03 s |

Each development configuration generated 24 answers. The baseline annotations were researcher-reviewed; enhanced variants used AI-assisted batch annotations, limiting direct comparability.

A retrieval-depth diagnostic found that fully supported expected elements increased from 17 of 32 at top three to 21 at top five and 23 at top eight. However, more evidence alone did not ensure better answers: C increased unsupported claims and frequently exceeded the requested word limit.

D achieved a preliminary 35% relative completeness improvement and 91.67% word-limit compliance, but citation correctness and coverage declined. D was frozen for held-out testing.

### Held-out results and evaluation reliability

The baseline and D generated 36 answers each across three runs on 12 questions.

| Metric | Baseline | D | Relative change |
|---|---:|---:|---:|
| Completeness | 79.17% | 93.06% | +17.54% |
| Citation correctness | 93.51% | 96.67% | +3.37% |
| Unsupported claim rate | 13.18% | 3.36% | −74.49% |
| Word-limit compliance | 83.33% | 97.22% | +16.67% |
| Mean generation latency | 20.82 s | 27.43 s | +31.75% |

These are preliminary automated scores, not validated final results. Review identified overly generous completeness judgments, incorrect citation associations and placeholder claims. The same model was used for generation and automated judging, introducing additional bias. A separate AI-assisted completeness reassessment did not confirm the initial improvement. Its reliability was not independently established either.

**Conclusion:** Answer-generation optimization did not conclusively meet the predefined acceptance criterion. The apparent reduction in unsupported claims is promising but unverified and was not the primary acceptance metric. These experiments showed that better prompting cannot reliably compensate for missing knowledge and that evaluation quality is itself a critical constraint.

## 6. Knowledge base enrichment — Enhanced E

### Motivation and design

The earlier experiments suggested that many software-specific questions lacked suitable evidence in the textbook corpus. Enhanced E therefore expanded the knowledge base rather than adding further retrieval or generation complexity.

The original semantic retriever, embedding model, top-three retrieval depth, LLM and answer prompt were retained. A separate ChromaDB index preserved the original baseline for comparison.

### Knowledge sources

| Source group | Passages |
|---|---:|
| Original GIS textbooks | 6,099 |
| QGIS 3.44 documentation | 584 |
| Original AI-assisted ArcGIS educational notes | 324 |
| **Enhanced E total** | **7,007** |

The corpus increased by 908 passages (14.89%). QGIS material was obtained from the official documentation repository, branch `release_3.44`, revision `b239fc9a2e3bf809dde8562fedcae8b1a7c62416`. Documentation attribution, source URLs, section metadata and GNU FDL 1.3-or-later license information were retained. Redistribution remains subject to applicable license requirements.

QGIS preprocessing initially produced 529 passages. Section-aware chunking was introduced to avoid mixing unrelated algorithm descriptions, producing 584 passages from 12 selected documents.

The ArcGIS notes cover geoprocessing, geodatabases, coordinate systems, topology and data quality, spatial analysis, ArcPy automation and ArcGIS Enterprise. All 324 numbered sections became individual chunks, including 44 containing code. Token-length checks confirmed that none exceeded the embedding model's 256-token limit.

The ArcGIS notes are AI-assisted educational material, not official Esri documentation. Technical review and code execution testing remain pending. Restricted Esri website content was not scraped or indexed. PostGIS and Utility Network were excluded from this experiment.

### Pilot evaluation

Five diagnostic questions tested the expanded coverage.

| Metric | Baseline | Enhanced E |
|---|---:|---:|
| Precision@3 | 33.33% | 66.67% |
| MRR@3 | 60.00% | 100.00% |
| Evidence availability | 60.00% | 100.00% |

The pilot suggested improved coverage of software-specific workflows, especially ArcPy and ArcGIS Enterprise. It was exploratory, used AI-assisted relevance judgments and was not sufficient to establish the final improvement.

## 7. Enhanced E benchmark results

### Experimental setup

The separate 30-question benchmark contained five questions in each of six categories: GIS fundamentals, QGIS, ArcGIS geoprocessing, geodatabase/data quality, ArcPy automation and ArcGIS Enterprise.

Both systems retrieved three passages per question over three runs, using shared query embeddings and alternating execution order. The indexes reported the same L2 distance metric. There were 180 retrieval operations and 540 passage occurrences, reduced to 143 unique question–passage pairs for annotation (73.52% reduction).

The initial AI-assisted annotations contained 49 relevant and 94 irrelevant pairs. A subsequent AI-assisted partial audit recorded 34 agreements out of 36 reassessed pairs and two corrections. Both corrections affected baseline-only passages. Revised labels contained 47 relevant and 96 irrelevant pairs. Original and revised results are retained to make the effect of the corrections transparent.

### Aggregate retrieval results

| Metric | Baseline (initial) | E (initial) | Relative improvement |
|---|---:|---:|---:|
| Precision@3 | 25.56% | 47.78% | +86.96% |
| MRR@3 | 30.56% | 66.67% | +118.18% |
| Evidence availability | 36.67% | 70.00% | +90.91% |

| Metric | Baseline (revised) | E (revised) | Absolute gain | Relative improvement |
|---|---:|---:|---:|---:|
| **Precision@3** | **23.33%** | **47.78%** | **24.44 pp** | **104.76%** |
| MRR@3 | 28.33% | 66.67% | 38.33 pp | 135.29% |
| Evidence availability | 30.00% | 70.00% | 40.00 pp | 133.33% |

Revised precision corresponds to 21 relevant passages out of 90 for baseline and 43 out of 90 for Enhanced E per run. Thirteen questions improved, 16 remained unchanged and one degraded. Both configurations returned identical rankings across all three runs, with zero observed run-to-run variation in retrieval scores.

The numerical 30% target was exceeded for both predefined retrieval metrics under both annotation versions. This result is conditional on the relevance labels and benchmark design; it is not an independently verified acceptance result.

### Category-level Precision@3 (revised)

| Category | Baseline | Enhanced E |
|---|---:|---:|
| GIS fundamentals | 80.00% | 80.00% |
| QGIS | 33.33% | 60.00% |
| ArcGIS geoprocessing | 20.00% | 20.00% |
| Geodatabase and data quality | 0.00% | 26.67% |
| ArcPy automation | 0.00% | 46.67% |
| ArcGIS Enterprise | 6.67% | 53.33% |

The largest gains occurred in software-specific categories with limited textbook coverage. General GIS fundamentals retained their baseline performance. Geoprocessing did not improve in aggregate. Relative improvement is undefined for categories with a zero baseline; their gains are expressed as absolute differences.

### Source contribution and latency

| Source group | Enhanced E retrieval occurrences | Share |
|---|---:|---:|
| Textbooks | 111 | 41.11% |
| QGIS documentation | 36 | 13.33% |
| ArcGIS educational notes | 123 | 45.56% |

New sources accounted for 58.89% of retrieved passages despite representing only 12.96% of the expanded corpus. This indicates that the added material was frequently selected for the targeted questions, although selection alone does not establish factual accuracy.

Mean database query latency was 2.6201 ms for baseline and 2.7272 ms for Enhanced E, an increase of approximately 4.09% (0.1071 ms). These timings exclude query embedding, model initialization and answer generation. They must not be interpreted as end-to-end response times.

## 8. Practical integration

Enhanced E was implemented using a separate enriched index, retriever and RAG pipeline. Source formatting distinguishes textbook page references, QGIS documentation sections and URLs, and unverified AI-assisted ArcGIS notes.

The Streamlit integration was designed to support switching between the original baseline and Enhanced E, displaying knowledge base statistics, sources and response times without replacing the original index.

A command-line smoke test on hosted versus referenced feature layers produced a relevant explanation citing the corresponding ArcGIS educational note in 36.93 seconds. This demonstrates functional retrieval and generation, not independently validated answer accuracy. The enrichment benchmark measured retrieval quality; a controlled end-to-end answer-quality comparison for Enhanced E remains necessary.

## 9. Reproducibility

The research scripts and evaluation artifacts are organized in the `advanced-rag` branch. Run commands from the GeoAssist project root using the configured Python environment.

| Purpose | Main scripts or artifacts |
|---|---|
| Baseline preparation | `prepare_all_books.py`, `ingest_all_books.py` |
| Retrieval variants | `hybrid_search.py`, `hybrid_search_v2.py` through `hybrid_search_v6.py` |
| Retrieval evaluation | `evaluation/evaluate_retrieval.py`, `evaluation/evaluate_heldout.py`, `evaluation/test_retrieval_stability.py` |
| Answer evaluation | `evaluation/answer_quality_questions.json`, `evaluation/evaluate_answer_quality.py`, `evaluation/generate_heldout_answers.py` |
| Enrichment preparation | `prepare_qgis_docs.py`, `prepare_arcgis_docs.py`, `combine_knowledge_chunks.py`, `ingest_enriched_knowledge.py` |
| Enrichment benchmark | `evaluation/enrichment_questions.json`, `evaluation/collect_enrichment_results.py` |
| Enrichment evaluation | `evaluation/evaluate_enrichment.py`, `evaluation/apply_enrichment_audit.py`, `evaluation/evaluate_enrichment_revised.py` |
| Enrichment results | `evaluation/enrichment_metrics.json`, `evaluation/enrichment_metrics_revised.json` |
| Application | `search_enriched_knowledge.py`, `enriched_rag_pipeline.py`, `app.py` |

The original and revised annotation files should be preserved alongside the evaluation scripts. Raw passage pools, generated indexes and local evaluation contexts are excluded from version control where appropriate. Rebuilding requires the original authorized source files, the pinned QGIS documentation revision, the ArcGIS notes, Python dependencies and local models. Consult the repository README for environment setup. Clean-machine reproduction and exact stored embedding equivalence have not been independently verified.

## 10. Limitations and final conclusion

The most important limitations are:

- Relevance judgments are AI-assisted, not independently validated by a GIS subject-matter expert. The partial audit is not an independent inter-annotator reliability study; 107 of 143 labels were not reassessed in that audit.
- The enrichment benchmark is deliberately software-oriented and may favor the added knowledge sources. Results cannot be generalized to all GIS questions or compared directly with earlier benchmarks of different difficulty.
- ArcGIS notes and their code examples require technical validation. Retrieving a relevant note does not guarantee that it is correct or current.
- The enriched corpus uses different preprocessing for new sources and re-embeds the original textbooks. The experiment therefore evaluates the complete enrichment configuration rather than isolating corpus size alone.
- Three repeated runs demonstrate observed ranking stability within the tested environment, not statistical confidence across independent datasets or restarts.
- Enhanced E has not undergone a controlled, independently reviewed end-to-end answer-quality evaluation. Its precision remains below 50%, leaving substantial room for improvement.

The research demonstrated that increasingly complex retrieval and generation techniques did not reliably solve the main knowledge coverage problem. Hybrid retrieval and reranking produced modest development gains but negligible held-out improvements at substantial latency cost. Multi-stage generation and prompt optimization produced inconsistent quality improvements and exposed weaknesses in automated evaluation.

Knowledge base enrichment was the most effective measured approach. Enhanced E increased revised Precision@3 from 23.33% to 47.78% (+104.76%) and MRR@3 from 28.33% to 66.67% (+135.29%), with negligible additional database query latency. Even before the partial annotation audit, both metrics exceeded the numerical 30% target.

**Final assessment:** Enhanced E is the preferred configuration for continued development. The measured retrieval improvements exceed the assignment's numerical threshold, but independent relevance validation and end-to-end answer-quality testing are needed before claiming conclusive acceptance or production readiness.
