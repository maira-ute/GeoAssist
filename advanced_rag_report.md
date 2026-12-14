# GeoAssist — Advanced RAG Optimization

## 1. Project Overview

GeoAssist is a local Retrieval-Augmented Generation (RAG) application
designed to assist GIS analysts, specialists, and students in finding
reliable information about Geographic Information Systems.

This project extends the original GeoAssist application by investigating
and improving the quality of its document retrieval subsystem.

## 2. Business Value and User Needs

The main objectives of GeoAssist are:

- Reduce the time spent searching GIS textbooks.
- Provide relevant and reliable GIS knowledge.
- Support professional learning and spatial analysis workflows.
- Provide traceable references to original information sources.
- Maintain local execution without paid API services.

Accurate retrieval is particularly important in GIS because incorrect
information about coordinate systems, spatial analysis, or geoprocessing
methods may lead to incorrect analytical decisions.

## 3. Baseline System Architecture

The original GeoAssist system uses the following components:

| Component | Implementation |
|---|---|
| Programming language | Python |
| User interface | Streamlit |
| Knowledge base | 7 GIS textbooks |
| Source pages | 2,288 |
| Indexed chunks | 6,099 |
| Chunk size | 150 words |
| Chunk overlap | 30 words |
| Embedding model | all-MiniLM-L6-v2 |
| Embedding dimensions | 384 |
| Vector database | ChromaDB |
| Language model | Llama 3.2 3B |
| LLM runtime | Ollama |
| Retrieval method | Semantic vector search |
| Retrieved chunks | Top 3 |

## 4. Problem Statement

The original system relies exclusively on semantic vector similarity
to retrieve relevant information.

Previous qualitative testing identified several limitations:

- Some retrieved passages may be insufficiently relevant.
- Specialized GIS terminology may not always be retrieved effectively.
- Irrelevant context may reduce the quality of generated answers.
- Generated answers occasionally contain unsupported statements.
- No automated retrieval evaluation framework currently exists.

These observations motivate a systematic investigation of retrieval
quality. Their frequency and severity will be established through
automated baseline evaluation.

## 5. Research Objective

The primary objective is to improve the relevance of retrieved GIS
knowledge while maintaining acceptable retrieval performance.

The target is to achieve at least a 30% relative improvement in
at least one selected retrieval quality metric, supported by
reproducible experimental measurements.

## 6. Selected Evaluation Metrics

### 6.1. Precision@3 — Primary Metric

Precision@3 measures the proportion of relevant passages among
the three retrieved passages.

Precision@3 = Number of relevant retrieved chunks / 3

The final score is averaged across all evaluation questions.

This metric is valuable because irrelevant passages introduce noise
into the context provided to the language model.

### 6.2. Mean Reciprocal Rank (MRR@3) — Secondary Metric

MRR@3 measures the ranking position of the first relevant passage.

Reciprocal Rank = 1 / Rank of the first relevant passage

If no relevant passage appears in the top three results,
the reciprocal rank is zero.

MRR@3 is calculated as the mean reciprocal rank across all
evaluation questions.

This metric evaluates whether the retrieval system prioritizes
useful information.

### 6.3. Retrieval Latency — Supporting Metric

Retrieval latency measures the time required to retrieve and rank
relevant passages, excluding LLM answer generation.

This metric will be monitored to evaluate the performance cost
of retrieval enhancements.

### 6.4. Relative Improvement

Relative improvement will be calculated as:

Improvement (%) = ((Enhanced score - Baseline score)
                   / Baseline score) * 100

This formula applies to positive baseline scores for metrics
where higher values indicate better performance.

## 7. Evaluation Dataset

A Golden Dataset of approximately 50 GIS-related questions
will be prepared.

The dataset will cover:

- GIS fundamentals.
- Coordinate systems and projections.
- Spatial analysis.
- Specialized GIS terminology.
- Practical GIS applications.

Questions will include direct technical queries, natural-language
questions, and paraphrased formulations.

Relevant passages will be validated against the original knowledge
base using unique chunk identifiers.

The dataset will be divided into development and held-out test
subsets. Related paraphrases will remain in the same subset.

Relevance judgments will be established before comparing system
configurations. Unjudged passages will not automatically be
classified as irrelevant.

## 8. Experimental Methodology

The evaluation process will include:

1. Preserve the original retrieval implementation.
2. Prepare and validate the Golden Dataset.
3. Implement an automated retrieval evaluation script.
4. Measure baseline retrieval quality.
5. Analyze retrieval failures.
6. Select and implement an appropriate enhancement.
7. Repeat evaluation under equivalent conditions.
8. Compare results and investigate remaining limitations.
9. Select the best-performing configuration.

Each configuration will be evaluated using the same knowledge base,
evaluation questions, relevance criteria, and final retrieval depth.

Measurements will be repeated three times to assess run-to-run
variability. Paired per-question comparisons will also be used
to assess the reliability of observed improvements.

Model versions, retrieval parameters, and experimental configurations
will be documented to support reproducibility.

## 9. Proposed Enhancement Strategy

### Experiment 1: Hybrid Search

The first proposed enhancement combines:

- Semantic vector search using ChromaDB.
- Lexical keyword search using BM25.
- Reciprocal Rank Fusion (RRF) to combine retrieval rankings.

The hypothesis is that combining semantic and lexical retrieval
will improve the identification of relevant GIS passages,
particularly for specialized terminology and technical queries.

The final decision to implement this enhancement will be based
on baseline error analysis.

### Experiment 2: Reranking (Optional)

If hybrid search does not provide sufficient improvement,
a cross-encoder reranking model may be investigated.

The need for additional experiments will depend on measured
results and identified retrieval weaknesses.

## 10. Acceptance Criteria

The experiment will be considered successful if:

- At least one selected quality metric improves by 30% or more
  relative to its baseline value.
- The improvement exceeds normal measurement fluctuations.
- The improvement is demonstrated on held-out evaluation questions.
- The evaluation process is automated and reproducible.
- The enhanced retrieval method is integrated into GeoAssist.
- Experimental results and limitations are documented.

## 11. Experimental Results

Pending baseline evaluation.

| Metric | Baseline | Enhanced | Relative Improvement |
|---|---|---|---|
| Precision@3 | Pending | Pending | Pending |
| MRR@3 | Pending | Pending | Pending |
| Retrieval latency | Pending | Pending | Pending |

## 12. Experimental Iterations

To be updated after each experiment.

## 13. Limitations

To be updated based on experimental findings.

## 14. Final Conclusions

Pending completion of the experiments.

## 15. Golden Dataset Preparation and Annotation Pilot

### 15.1. Candidate Pool Generation

A dataset of 50 GIS questions was prepared across five
categories, with 10 questions per category.

Candidate passages were retrieved using two methods:

- Semantic vector search: top 10 passages.
- BM25 lexical search: up to 10 passages.

The retrieved passages were combined, deduplicated,
and shuffled to reduce annotation bias.

| Parameter | Value |
|---|---:|
| Evaluation questions | 50 |
| Knowledge base chunks | 6099 |
| Candidate passages | 874 |
| Average candidates per question | 17.48 |

### 15.2. Technical Issue During Candidate Collection

Initial database operations encountered a ChromaDB
HNSW index loading error.

The original retrieval script remained functional.

Candidate collection succeeded after aligning the
database connection path with the original retrieval
implementation and removing preliminary database checks.

The database was not rebuilt. The underlying cause
of the error remains unconfirmed.

### 15.3. Relevance Annotation Tool

A local Streamlit application was developed to support
manual relevance annotation.

Each passage can be classified as relevant,
not relevant, or left unreviewed.

Annotation progress is automatically saved locally.

### 15.4. AI-Assisted Annotation Pilot

To investigate whether automated relevance suggestions
could reduce manual annotation effort, a pilot experiment
was conducted using the local Llama 3.2 3B model.

The experiment used question Q001:
"What is a Geographic Information System?"

The reference labels were prepared through AI-assisted
annotation and applied by the project author.

| Metric | Result |
|---|---:|
| Evaluated passages | 18 |
| Reference relevant passages | 14 |
| Reference irrelevant passages | 4 |
| Matching labels | 17 |
| Disagreements | 1 |
| Invalid responses | 0 |
| Annotation agreement | 94.44% |
| Relevant passage precision | 100% |
| Relevant passage recall | 92.86% |

### 15.5. Preliminary Conclusions

The local language model demonstrated promising
agreement with the reference annotations.

The only disagreement involved a passage describing
the general purpose and technological components of GIS.

However, the pilot was limited to one question,
and the reference labels were AI-assisted.
The results therefore do not establish independent
annotation accuracy or general reliability.

Additional validation across different GIS categories
is required before broader automated annotation.

These measurements evaluate annotation agreement,
not the retrieval performance of GeoAssist.


### 15.6. Expanded AI Annotation Pilot

The initial annotation experiment was expanded to five
questions representing all five GIS evaluation categories.

A total of 78 candidate passages were evaluated using
the same model, prompt, and generation parameters
as in the initial pilot.

| Question | Category | Passages | Agreement | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|
| Q001 | Fundamentals | 18 | 94.44% | 100% | 92.86% | 96.30% |
| Q013 | Coordinate systems | 14 | 85.71% | 81.82% | 100% | 90.00% |
| Q025 | Spatial analysis | 13 | 92.31% | 100% | 91.67% | 95.65% |
| Q033 | Terminology | 13 | 46.15% | 75.00% | 33.33% | 46.15% |
| Q042 | Practical applications | 20 | 70.00% | 0% | 0% | 0% |
| Overall | All categories | 78 | 78.21% | 92.31% | 72.00% | 80.90% |

Total execution time: 365.35 seconds.

### 15.7. Error Analysis

The expanded pilot produced:

- True positives: 36
- True negatives: 25
- False positives: 3
- False negatives: 14
- Invalid responses: 0

The dominant error type was false negatives.

The model demonstrated high agreement for foundational
GIS concepts and kriging but struggled with MAUP and
practical GIS questions.

For Q042, the model classified every candidate as
irrelevant, including a passage explaining buffer
analysis.

This demonstrates that agreement alone can be
misleading when the distribution of relevant and
irrelevant passages is imbalanced.

Potential causes include:

- Insufficient understanding of indirect relevance.
- Difficulty connecting practical questions with
  specialized GIS methodology.
- Limitations of the small local language model.
- Insufficient guidance in the annotation prompt.

These explanations are hypotheses rather than
confirmed causes.

### 15.8. Additional Retrieval Observations

Manual review of candidate passages identified
several potential retrieval weaknesses:

- Retrieval of textbook indexes and tables of contents.
- Retrieval of unanswered textbook exercises.
- Keyword matches without meaningful answer content.
- Vocabulary mismatch between practical questions
  and specialized GIS terminology.
- Relevant passages containing potential factual errors.

These observations motivate further investigation
of hybrid retrieval, query rewriting, content
filtering, and reranking.

### 15.9. Pilot Conclusion and Next Iteration

The current annotation approach is not sufficiently
reliable for fully automated golden dataset creation.

An improved few-shot annotation prompt will be tested
to investigate whether examples of direct and indirect
relevance can improve agreement.

The same five pilot questions will be used for
development comparisons. Results on these questions
will not constitute independent validation.

Reference annotations remain AI-assisted and require
human verification.

The annotation experiment supports evaluation dataset
preparation. Its results do not represent an improvement
in GeoAssist retrieval performance and do not count
toward the assignment's 30% improvement requirement.

### 15.10. Annotation Experiment V2: Few-Shot Prompting

The second annotation experiment introduced six
examples demonstrating direct relevance, indirect
relevance, applicable GIS methods, superficial
keyword matches, and non-informative content.

The model, evaluation passages, reference labels,
and generation parameters remained unchanged.

The objective was to reduce false negatives while
maintaining high precision.

| Metric | V1: Zero-shot | V2: Few-shot |
|---|---:|---:|
| Evaluated passages | 78 | 78 |
| Matching labels | 61 | 56 |
| Disagreements | 17 | 22 |
| Agreement | 78.21% | 71.79% |
| Precision | 92.31% | 81.82% |
| Recall | 72.00% | 72.00% |
| F1 score | 80.90% | 76.60% |
| True positives | 36 | 36 |
| True negatives | 25 | 20 |
| False positives | 3 | 8 |
| False negatives | 14 | 14 |
| Invalid responses | 0 | 0 |
| Execution time (s) | 365.35 | 358.01 |

#### Category-Level Comparison

| Question | V1 Agreement | V2 Agreement |
|---|---:|---:|
| Q001 | 94.44% | 66.67% |
| Q013 | 85.71% | 64.29% |
| Q025 | 92.31% | 100.00% |
| Q033 | 46.15% | 76.92% |
| Q042 | 70.00% | 60.00% |

### 15.11. Analysis of the Unsuccessful Iteration

Few-shot prompting did not improve overall annotation
agreement. Agreement decreased by 6.42 percentage
points, while the number of false positives increased
from three to eight.

The number of false negatives remained unchanged.

Although improvements were observed for kriging and
MAUP, performance deteriorated for foundational
concepts, coordinate systems, and practical questions.

The model continued to demonstrate zero recall for
Q042, failing to identify any of its six reference-
relevant passages.

Potential explanations include model capacity
limitations, prompt sensitivity, and difficulties
recognizing indirect relevance.

These explanations require further investigation
and are not established causal findings.

### 15.12. Revised Evaluation Dataset Strategy

Neither annotation experiment demonstrated sufficient
reliability to justify fully automated relevance
labeling.

Further annotation prompt optimization was therefore
deprioritized to maintain focus on the primary
research objective: improving GeoAssist retrieval.

A pooled relevance judgment strategy was selected.

The revised approach will:

1. Preserve the original evaluation questions.
2. Collect the top three passages from baseline
   semantic retrieval.
3. Collect the top three passages from a fixed
   hybrid retrieval configuration.
4. Merge and deduplicate the retrieved passages.
5. Hide retrieval method identities during annotation.
6. Reuse existing reference labels where applicable.
7. Review all remaining passages in the reduced pool.
8. Freeze relevance judgments before metric comparison.

For 50 questions and two retrieval methods, the
maximum candidate pool contains 300 question-passage
pairs before deduplication.

Compared with the original pool of 874 candidates,
this represents a reduction of at least 65.7%.

The pilot questions and related concepts will be
treated as development data rather than independent
held-out evaluation data.

The resulting judgments will support Precision@3
and MRR@3 comparisons for the evaluated methods.
They will not represent exhaustive relevance
judgments across the entire knowledge base.

Any additional retrieval method returning unjudged
passages will require supplementary blinded
annotation before comparison.

### 15.13. Annotation Research Conclusion

The experiments demonstrated that a small local
language model can provide useful annotation
suggestions but may produce unreliable judgments,
particularly for practical GIS questions.

The experiments also demonstrated that few-shot
prompting does not necessarily improve performance.

All reference annotations remain AI-assisted and
require human verification.

Both experiments are retained as documented research
iterations supporting evaluation dataset preparation.

Neither experiment constitutes an improvement in
GeoAssist retrieval performance or satisfies the
assignment's 30% improvement requirement.

## 16. Retrieval Implementation and Initial Diagnostics

### 16.1. Baseline Verification

The original semantic retrieval system was successfully
executed without modifications.

The test question was:

"What is the difference between raster and vector data?"

All three retrieved passages were judged relevant
during preliminary qualitative inspection.

### 16.2. Hybrid Retrieval Implementation

A separate HybridRetriever class was implemented
in hybrid_search.py.

The initial configuration includes:

- Semantic retrieval using the existing embedding model.
- Keyword retrieval using BM25Okapi.
- Ten candidates from each retrieval method.
- Equal-weight Reciprocal Rank Fusion.
- RRF ranking constant: 60.
- Final retrieval depth: three passages.
- Deterministic chunk-ID tie-breaking.

The original semantic retrieval implementation
was preserved.

### 16.3. Preliminary Retrieval Comparison

| Metric | Semantic V1 | Hybrid V2 |
|---|---:|---:|
| Relevant passages | 3 | 2 |
| Precision@3 | 100% | 66.67% |
| MRR@3 | 1.00 | 1.00 |

The preliminary relative change in Precision@3
was -33.33%.

These results represent a single development question
and do not establish overall retrieval performance.

### 16.4. Retrieval Failure Investigation

The diagnostic script inspect_retrieval.py was
created to inspect semantic, BM25, and fused rankings.

An irrelevant textbook exercise passage
(gisbook7_p583_c1) ranked first in BM25 but did not
appear in the semantic top ten.

After Reciprocal Rank Fusion, this passage ranked
third with a score of 0.016393.

The first-ranked semantic passage
(gisbook7_p74_c2) received an identical RRF score
but ranked fourth due to alphabetical chunk-ID
tie-breaking.

Two potential retrieval weaknesses were identified:

1. BM25 tokenization retains common question words,
   which may contribute to irrelevant keyword matches.

2. Equal RRF scores are resolved using chunk IDs
   rather than a relevance-oriented criterion.

The tie-breaking behavior was confirmed through
ranking diagnostics. The contribution of individual
query terms to the BM25 failure remains a hypothesis.

### 16.5. Proposed Improvements

Potential subsequent retrieval experiments include:

- Stop-word removal in BM25 tokenization.
- Semantic-priority RRF tie-breaking.
- Filtering non-informative textbook content.
- Reranking retrieved candidates.

These techniques will be evaluated separately where
practical to isolate their effects.

Q002 will be included in the development subset
because its retrieval results have already informed
potential enhancement decisions.

The next milestone is automated retrieval evaluation
using pooled relevance judgments across the
evaluation dataset.

### 16.6. Automated Retrieval Collection

The collect_retrieval_results.py script was implemented
to execute baseline semantic retrieval and hybrid
retrieval across all 50 evaluation questions.

Both methods returned three passages per question.

The ranked retrieval results were preserved separately
from the blinded candidate annotation pool.

| Metric | Result |
|---|---:|
| Evaluation questions | 50 |
| Retrieval methods | 2 |
| Final retrieval depth | 3 |
| Semantic retrieval results | 150 |
| Hybrid retrieval results | 150 |
| Shared question-passage pairs | 83 |
| Semantic-only pairs | 67 |
| Hybrid-only pairs | 67 |
| Unique candidate pairs | 217 |
| Reused annotations | 20 |
| Remaining annotations | 197 |
| Average candidates per question | 4.34 |
| Average top-three overlap | 55.33% |

### 16.7. Annotation Workload Optimization

The original candidate pool contained 874
question-passage pairs.

By pooling only the top-three results from both
retrieval methods, the annotation pool was reduced
to 217 unique pairs.

This represents a 75.17% reduction in candidate
pool size.

Twenty existing relevance annotations were reused,
leaving 197 additional judgments to complete.

The original annotations and candidate pool
were preserved.

The reduced pool is sufficient for evaluating
Precision@3 and MRR@3 for the collected rankings,
provided all retrieved passages are judged.

### 16.8. Preliminary Retrieval Overlap Analysis

The two retrieval methods shared 83 out of
150 retrieved question-passage pairs.

Each method contributed 67 unique pairs.

This corresponds to an average top-three
membership overlap of 55.33%.

The difference demonstrates that hybrid retrieval
changes the retrieved context substantially.

However, retrieval diversity alone does not
demonstrate improved relevance or answer quality.

Further relevance annotation and automated
metric calculation are required.

The candidate pool reduction is an improvement
in evaluation efficiency, not a demonstrated
improvement in GeoAssist retrieval quality.

## 17. Experiment 1 — Hybrid Retrieval Evaluation

### 17.1. Experimental Setup

The first retrieval experiment compared the original semantic vector search with a hybrid retrieval approach combining semantic search, BM25 keyword retrieval, and Reciprocal Rank Fusion (RRF).

The evaluation dataset was divided into:

- Development subset: 18 questions.
- Held-out subset: 32 questions.

The development subset contained 80 unique question-passage pairs. All pairs were annotated using AI-assisted relevance assessment, resulting in 60 relevant and 20 irrelevant pairs.

Both retrieval methods were evaluated using the same knowledge base, questions, relevance labels, and retrieval depth of three passages.

### 17.2. Quantitative Results

| Metric | Semantic Baseline | Hybrid V1 | Relative Improvement |
|---|---:|---:|---:|
| Precision@3 | 0.7407 | 0.7778 | +5.00% |
| MRR@3 | 0.8056 | 0.9167 | +13.79% |

The hybrid retrieval approach increased the number of relevant retrieved passages from 40 to 42 out of 54 retrieval positions.

The number of irrelevant retrieved passages decreased from 14 to 12, representing a 14.29% relative reduction in retrieval errors.

### 17.3. Per-Question Analysis

Based on Precision@3:

- Improved questions: 4 out of 18.
- Unchanged questions: 12 out of 18.
- Degraded questions: 2 out of 18.

Improvements were observed for questions concerning WGS 84, spatial interpolation, ecological fallacy, and rainfall estimation.

Performance degradation was observed for questions concerning raster and vector data and inverse distance weighting.

Neither retrieval method successfully retrieved relevant passages within the first three results for the practical question concerning buildings located within 500 meters of a river.

### 17.4. Error Analysis

The relevance annotation process identified several recurring sources of retrieval noise:

- Tables of contents and indexes.
- Bibliographic references.
- Unanswered textbook exercises.
- Superficial keyword matches.
- Passages containing related terminology but unrelated explanations.

The hybrid retrieval method improved retrieval performance for some specialized GIS concepts. However, keyword retrieval also introduced irrelevant passages in certain cases.

### 17.5. Metric Limitations

The relatively high baseline performance limits the maximum achievable relative improvement.

The maximum theoretical relative improvement in Precision@3 is 35%, while the maximum theoretical relative improvement in MRR@3 is approximately 24.14% on the development subset.

Therefore, achieving a 30% relative improvement in MRR@3 is mathematically impossible on this subset.

Precision@3 remains the primary optimization metric.

### 17.6. Experiment Conclusion

The first hybrid retrieval experiment demonstrated a positive improvement in both selected retrieval metrics. However, the improvement did not reach the predefined 30% target.

The results justify further investigation of keyword preprocessing, ranking fusion, and retrieval noise reduction.

The next experiment will investigate whether removing common English stopwords from BM25 tokenization improves retrieval relevance.

### 17.7. Evaluation Limitations

These results represent an initial development evaluation using previously collected retrieval outputs and AI-assisted relevance annotations.

Repeated retrieval runs, latency measurements, independent relevance verification, and held-out evaluation have not yet been completed.

Consequently, the observed improvements should be considered preliminary rather than evidence of statistically reliable generalization.

## 18. Experiment 2 — Hybrid Retrieval with Stopword Removal

### 18.1. Research Hypothesis

The initial hybrid retrieval implementation demonstrated that keyword-based retrieval could introduce irrelevant passages into the final ranked results.

Common English words may contribute unnecessary noise to BM25 scoring. Removing stopwords from both indexed passages and search queries was therefore proposed as a potential improvement to keyword retrieval quality.

### 18.2. Implementation

A second hybrid retrieval implementation was created in `hybrid_search_v2.py`.

The enhancement included:

- English stopword removal using `sklearn.feature_extraction.text.ENGLISH_STOP_WORDS`.
- Consistent preprocessing of indexed passages and search queries.
- Handling of empty queries after stopword removal.

All other retrieval parameters remained unchanged:

- Embedding model: all-MiniLM-L6-v2.
- Vector database: ChromaDB.
- Keyword retrieval: BM25.
- Candidate retrieval depth: 10 per retrieval method.
- Rank fusion: Reciprocal Rank Fusion (RRF).
- RRF constant: 60.
- Final retrieval depth: 3.

This controlled modification was designed to isolate the effect of stopword removal.

### 18.3. Initial Qualitative Validation

The raster-versus-vector question (Q002), previously identified as a failure case in Hybrid V1, was used for initial validation.

After stopword removal, the irrelevant textbook exercise was no longer present in the top three retrieved passages.

Precision@3 for this question increased from 0.6667 to 1.0000, restoring the original semantic baseline performance.

### 18.4. Candidate Collection and Annotation

Hybrid V2 was evaluated using the existing development dataset of 18 questions.

The combined candidate pool included the top three results from semantic retrieval, Hybrid V1 and Hybrid V2.

| Annotation metric | Value |
|---|---:|
| Unique question-passage pairs | 94 |
| Existing annotations reused | 80 |
| New annotations required | 14 |
| Newly annotated relevant passages | 13 |
| Newly annotated irrelevant passages | 1 |
| Total relevant passages in pool | 73 |
| Total irrelevant passages in pool | 21 |
| Annotation completion | 100% |

Existing annotations were preserved to maintain consistency between experiments.

New passages were reviewed using the same AI-assisted relevance annotation methodology.

The held-out dataset was not evaluated.

### 18.5. Quantitative Evaluation Results

| Retrieval method | Precision@3 | MRR@3 |
|---|---:|---:|
| Semantic baseline | 0.7407 | 0.8056 |
| Hybrid V1 | 0.7778 | 0.9167 |
| Hybrid V2 | 0.8148 | 0.8889 |

Relative improvements:

| Comparison | Precision@3 | MRR@3 |
|---|---:|---:|
| Hybrid V1 vs. baseline | +5.00% | +13.79% |
| Hybrid V2 vs. baseline | +10.00% | +10.34% |
| Hybrid V2 vs. Hybrid V1 | +4.76% | -3.03% |

The number of irrelevant retrieved passages decreased from 14 in the semantic baseline to 10 in Hybrid V2, corresponding to a relative retrieval noise reduction of 28.57%.

### 18.6. Per-Question Analysis

Compared with Hybrid V1:

- Two questions demonstrated improved Precision@3.
- Sixteen questions maintained their previous Precision@3.
- No questions demonstrated reduced Precision@3.

The most notable improvements were:

- Q002: Precision@3 increased from 0.6667 to 1.0000.
- Q044: Precision@3 increased from 0.3333 to 0.6667.

The rainfall estimation question demonstrated that improved keyword preprocessing can help retrieve passages containing practical GIS implementation guidance.

However, Q042 continued to retrieve no relevant passages within the top three results.

### 18.7. Metric Trade-Offs

Although stopword removal improved retrieval precision, MRR@3 decreased relative to Hybrid V1.

This indicates that increasing the total number of relevant passages does not necessarily improve the ranking position of the first relevant passage.

Consequently, both metrics remain important for evaluating retrieval quality.

Hybrid V2 was selected as the current development configuration because Precision@3 is the primary research metric.

### 18.8. Limitations

The observed 10% relative improvement in Precision@3 remains below the target of 30%.

The results are based on a small development dataset and AI-assisted relevance annotations. They do not yet demonstrate generalization to unseen questions.

Repeated retrieval experiments, latency measurements and held-out evaluation remain necessary.

The contribution of individual stopwords to the original BM25 ranking errors was not independently measured.

### 18.9. Conclusion and Next Research Direction

Stopword removal was a successful incremental enhancement for the primary retrieval metric.

However, further optimization is required to improve difficult questions and ranking quality.

The next experiment will investigate semantic reranking of candidates retrieved through hybrid search. A reranking model may improve the final selection of passages by evaluating the relationship between each question and candidate passage more directly.

## 19. Experiment 3 — Cross-Encoder Reranking (Hybrid V3)

### 19.1. Research Hypothesis

Although Hybrid V2 improved retrieval precision through stopword removal, its ranking mechanism relied on Reciprocal Rank Fusion rather than direct question-passage relevance estimation.

The hypothesis was that a pretrained cross-encoder could improve retrieval quality by evaluating the semantic relationship between each question and its candidate passages.

### 19.2. Implementation

A new retrieval configuration, Hybrid V3, was implemented in `hybrid_search_v3.py`.

Configuration:

- Embedding model: `all-MiniLM-L6-v2`
- Keyword retrieval: BM25 with English stopword removal
- Semantic candidate depth: 10
- Keyword candidate depth: 10
- RRF constant: 60
- Reranking model: `cross-encoder/ms-marco-MiniLM-L6-v2`
- Execution device: CPU
- Reranking batch size: 8
- Final retrieval depth: 3

The cross-encoder evaluated all unique candidates retrieved by semantic and keyword search. Candidates were ranked by their cross-encoder scores, with RRF scores used as a secondary sorting criterion.

The knowledge base, embedding model, chunking configuration and evaluation metrics remained unchanged.

### 19.3. Preliminary Diagnostic Analysis

Question Q042 was selected for preliminary testing:

*How can I identify buildings located within 500 meters of a river?*

The question had previously achieved zero Precision@3 across the semantic baseline, Hybrid V1 and Hybrid V2.

Hybrid V3 also failed to retrieve relevant passages within the top three results.

Further inspection revealed:

- 20 unique candidate passages.
- No overlap between the semantic and keyword candidate lists.
- A relevant passage describing distance-based buffer analysis was present at semantic rank 9.
- This passage appeared at rank 17 after RRF.
- Cross-encoder reranking did not improve its position.

The results demonstrated that reranking alone was insufficient to resolve this retrieval failure.

A potential explanation is the vocabulary mismatch between natural-language questions and technical GIS terminology. Numerical expressions may also contribute to irrelevant retrieval results. These explanations remain hypotheses requiring further testing.

### 19.4. Evaluation Dataset

The experiment used the same 18 development questions and evaluation criteria as the previous experiments.

| Annotation statistic | Value |
|---|---:|
| Development questions | 18 |
| Retrieval methods | 4 |
| Unique question-passage pairs | 114 |
| Previously annotated pairs | 94 |
| Newly annotated pairs | 20 |
| Newly relevant passages | 15 |
| Newly irrelevant passages | 5 |
| Total relevant pairs | 88 |
| Total irrelevant pairs | 26 |
| Annotation completion | 100% |

Existing relevance labels were preserved. Additional passages were evaluated using the same AI-assisted relevance annotation procedure.

The held-out dataset remained unscored.

### 19.5. Quantitative Results

| Retrieval method | Precision@3 | MRR@3 | Relevant passages |
|---|---:|---:|---:|
| Semantic baseline | 0.7407 | 0.8056 | 40 |
| Hybrid V1 | 0.7778 | 0.9167 | 42 |
| Hybrid V2 | 0.8148 | 0.8889 | 44 |
| Hybrid V3 | 0.8148 | 0.9167 | 44 |

Relative improvements:

| Comparison | Precision@3 | MRR@3 |
|---|---:|---:|
| V3 vs. semantic baseline | +10.00% | +13.79% |
| V3 vs. Hybrid V1 | +4.76% | 0.00% |
| V3 vs. Hybrid V2 | 0.00% | +3.13% |

Hybrid V3 maintained the highest observed Precision@3 while recovering the highest observed MRR@3.

### 19.6. Per-Question Analysis

Compared with Hybrid V2:

- One question improved in Precision@3.
- Sixteen questions remained unchanged.
- One question degraded.

| Question | Hybrid V2 | Hybrid V3 |
|---|---:|---:|
| Q003 — Spatial data | 0.6667 | 1.0000 |
| Q023 — Spatial interpolation | 1.0000 | 0.6667 |
| Q042 — Buildings near a river | 0.0000 | 0.0000 |

The improvement in Q003 was offset by the degradation in Q023, resulting in unchanged aggregate precision.

The increase in MRR indicates an improvement in the average reciprocal rank of the first relevant passage.

### 19.7. Business Value

Retrieving relevant passages earlier can improve the quality of context supplied to the language model.

Compared with the semantic baseline, Hybrid V3 reduced the number of irrelevant retrieved passages from 14 to 10, corresponding to a relative reduction of 28.57%.

However, this supporting observation does not replace the predefined primary evaluation metric.

Improvements in final answer accuracy, citation correctness and user productivity have not yet been independently demonstrated.

### 19.8. Limitations

- Cross-encoder reranking introduces additional computational overhead.
- Retrieval latency has not yet been measured.
- The reranker was pretrained on a general-purpose retrieval dataset rather than specialized GIS literature.
- Reranking cannot recover relevant passages that are absent from the candidate pool.
- Relevance annotations were AI-assisted and were not independently validated.
- Relevance labels do not guarantee factual correctness.
- The development dataset contains only 18 questions.
- Repeated-run stability and held-out performance have not yet been evaluated.

### 19.9. Experiment Conclusion

Experiment 3 produced a partial improvement.

The cross-encoder increased MRR@3 by 3.13% relative to Hybrid V2 while maintaining the same Precision@3.

Hybrid V3 currently provides the strongest combined retrieval quality among the tested configurations. However, its computational efficiency remains unverified.

The required 30% relative improvement in the predefined evaluation metrics has not yet been achieved.

### 19.10. Next Experiment

The next experiment will investigate LLM-powered query rewriting.

The objective is to reduce the vocabulary mismatch between natural-language questions and technical GIS terminology.

The proposed approach will use the local Llama model to generate GIS-oriented search queries while preserving the original question for answer generation.

The experiment will retain the existing knowledge base and evaluation metrics, allowing a controlled comparison with previous retrieval configurations.
## 20. Experiment 4 — LLM-Powered Query Rewriting (Hybrid V4)

### 20.1. Research Hypothesis

Previous experiments identified retrieval failures potentially associated with vocabulary mismatch between natural-language user questions and technical GIS literature.

The hypothesis was that LLM-powered query rewriting could improve retrieval by introducing relevant technical terminology and synonyms, thereby increasing the likelihood of retrieving useful passages.

### 20.2. Implementation

A query rewriting module was implemented in `query_rewriter.py` using the existing local Llama model.

Hybrid V4 was implemented in `hybrid_search_v4.py` as an extension of Hybrid V3.

Configuration:

- Query rewriting model: `llama3.2:3b`
- Temperature: 0.0
- Seed: 42
- Requested maximum query length: 40 words
- Semantic candidate depth: 10 per query
- BM25 candidate depth: 10 per query
- Maximum candidate pool: 40 unique passages
- RRF constant: 60
- Cross-encoder: `cross-encoder/ms-marco-MiniLM-L6-v2`
- Final retrieval depth: 3

Both the original and rewritten queries were used for retrieval. Identical queries were not processed twice.

Candidate rankings were combined using Reciprocal Rank Fusion. The cross-encoder subsequently evaluated candidate passages against the original question.

The original question was preserved for future answer generation.

### 20.3. Preliminary Query Rewriting Analysis

Four development questions were initially selected to inspect query rewriting quality.

| Question | Observation |
|---|---|
| Q002 — Raster and vector data | Concise reformulation preserving the original meaning |
| Q039 — Ecological fallacy | Minimal reformulation without meaningful terminology expansion |
| Q042 — Buildings near a river | Introduced proximity terminology but omitted buffer analysis |
| Q044 — Rainfall estimation | Introduced relevant interpolation methods and additional potentially distracting concepts |

The generated queries demonstrated inconsistent levels of technical expansion.

For Q042, the rewritten query was:

*Building proximity to waterbody within 500m radius.*

Despite the additional retrieval operations, Hybrid V4 returned the same three irrelevant passages as Hybrid V3.

### 20.4. Evaluation Dataset

The experiment retained the same 18 development questions and evaluation metrics.

| Annotation statistic | Value |
|---|---:|
| Development questions | 18 |
| Retrieval configurations | 5 |
| Unique question-passage pairs | 117 |
| Previously annotated pairs | 114 |
| Newly annotated pairs | 3 |
| Newly relevant pairs | 2 |
| Newly irrelevant pairs | 1 |
| Total relevant pairs | 90 |
| Total irrelevant pairs | 27 |
| Annotation completion | 100% |

Existing relevance annotations were preserved.

The held-out dataset remained unscored.

### 20.5. Quantitative Results

| Retrieval method | Precision@3 | MRR@3 | Relevant passages | Irrelevant passages |
|---|---:|---:|---:|---:|
| Semantic baseline | 0.7407 | 0.8056 | 40 | 14 |
| Hybrid V1 | 0.7778 | 0.9167 | 42 | 12 |
| Hybrid V2 | 0.8148 | 0.8889 | 44 | 10 |
| Hybrid V3 | 0.8148 | 0.9167 | 44 | 10 |
| Hybrid V4 | 0.8148 | 0.9167 | 44 | 10 |

Relative improvements:

| Comparison | Precision@3 | MRR@3 |
|---|---:|---:|
| V4 vs. semantic baseline | +10.00% | +13.79% |
| V4 vs. Hybrid V1 | +4.76% | 0.00% |
| V4 vs. Hybrid V2 | 0.00% | +3.13% |
| V4 vs. Hybrid V3 | 0.00% | 0.00% |

Hybrid V4 did not improve either predefined retrieval quality metric relative to Hybrid V3.

### 20.6. Per-Question Analysis

Compared with Hybrid V3:

- Zero questions improved in Precision@3.
- All 18 questions retained their previous Precision@3 values.
- Zero questions degraded in Precision@3.
- Fifteen questions retained identical ranked retrieval results.
- Three questions returned modified retrieval results.

The modified retrieval results occurred for Q001, Q011 and Q039.

Although two newly retrieved passages were relevant, they replaced previously relevant passages and therefore did not improve aggregate precision.

Q042 remained unresolved across all five retrieval configurations.

### 20.7. Preliminary Latency Measurement

Retrieval latency was recorded using Python's `time.perf_counter()`.

The measurements included query rewriting, semantic retrieval, keyword retrieval, rank fusion and cross-encoder reranking.

| Metric | Result |
|---|---:|
| Average retrieval latency | 3.37 seconds |
| Minimum retrieval latency | 1.79 seconds |
| Maximum retrieval latency | 5.89 seconds |
| Total experiment execution time | 60.64 seconds |

Initial retriever initialization and embedding and reranking model loading were excluded from the measurements. Ollama model residency was not explicitly controlled.

These measurements represent a single experimental run and do not establish a fair latency comparison with previous retrieval configurations.

### 20.8. Failure Analysis

Several potential explanations were identified:

1. Insufficient abstraction of natural-language questions into underlying GIS concepts.
2. Inconsistent introduction of useful technical terminology.
3. Introduction of potentially distracting concepts.
4. Retention of numerical expressions that may contribute to irrelevant retrieval matches.
5. Limitations of the cross-encoder when ranking candidates against the original question.
6. Limitations of the local language model in specialized GIS query reformulation.

Additionally, some rewritten queries contained Boolean syntax that was not explicitly supported by the BM25 implementation.

Different rewritten queries were observed for Q044 across separate executions despite fixed temperature and seed settings. Consequently, deterministic behavior cannot be assumed.

These explanations require further controlled testing.

### 20.9. Limitations

- The experiment combined query rewriting with candidate pool expansion, preventing isolation of their individual effects.
- Query rewriting introduced additional computational operations.
- Generated queries were not independently validated.
- The requested maximum query length was not programmatically enforced.
- Relevance annotations remained AI-assisted.
- Repeated-run stability has not yet been measured.
- Held-out performance has not yet been evaluated.
- Improvements in final answer quality were not measured.

### 20.10. Experiment Conclusion

Experiment 4 did not demonstrate additional retrieval quality improvements.

Hybrid V4 achieved the same Precision@3 and MRR@3 as Hybrid V3 while introducing a more complex retrieval pipeline.

Hybrid V3 remains the preferred configuration at this stage because it achieves equivalent measured retrieval quality without requiring an additional query rewriting operation.

The required 30% relative improvement in the predefined evaluation metrics remains unmet.

### 20.11. Next Experiment — Step-Back Prompting

The next experiment will investigate Step-back Prompting as an alternative query transformation strategy.

Unlike conventional query rewriting, Step-back Prompting will attempt to identify the underlying GIS principles, methods and concepts required to answer a specific user question.

The original question will be preserved, while the abstracted query will be used to expand retrieval coverage.

The objective is to improve retrieval for practical application questions and reduce the vocabulary mismatch between user requests and technical GIS literature.

The experiment will retain the existing knowledge base, development dataset and evaluation metrics.
## 21. Experiment 5 — Step-Back Prompting (Hybrid V5)

### 21.1. Research Hypothesis

Experiment 4 demonstrated that conventional query rewriting did not improve retrieval quality relative to Hybrid V3.

The hypothesis for Experiment 5 was that abstracting specific user questions into underlying GIS principles and technical methods would improve retrieval, particularly for practical application questions affected by vocabulary mismatch.

### 21.2. Implementation

A Step-back query transformation module was implemented in `step_back_rewriter.py`.

The implementation combined Step-back Prompting with Few-shot Prompting to guide the language model toward established GIS terminology.

Configuration:

- Language model: `llama3.2:3b`
- Temperature: 0.0
- Seed: 42
- Few-shot examples: 3
- Maximum transformed query length: 40 words
- Semantic candidate depth: 10 per query
- BM25 candidate depth: 10 per query
- Maximum candidate pool: 40 unique passages
- RRF constant: 60
- Cross-encoder: `cross-encoder/ms-marco-MiniLM-L6-v2`
- Final retrieval depth: 3

Automatic query cleanup was implemented to remove explanatory notes, introductory paragraphs and unnecessary prefixes, normalize whitespace and enforce the maximum query length.

Hybrid V5 was implemented in `hybrid_search_v5.py`.

Both the original question and the Step-back query were used for candidate retrieval. Candidate rankings were combined using Reciprocal Rank Fusion, followed by cross-encoder reranking against the original question.

The reranking configuration remained unchanged from Experiment 4.

### 21.3. Preliminary Query Transformation Analysis

Six development questions were selected for preliminary inspection.

The transformed queries generally demonstrated improved abstraction of practical questions into GIS methods.

For Q042, the original question was:

*How can I identify buildings located within 500 meters of a river?*

Conventional query rewriting produced:

*Building proximity to waterbody within 500m radius.*

Step-back Prompting produced:

*Building detection and proximity analysis using spatial joins, buffer operations, and proximity metrics.*

The Step-back query introduced relevant technical methods that were absent from the previous reformulation.

However, several limitations remained:

- The WGS 84 identifier was omitted from its transformed query.
- The UTM query incorrectly introduced pseudocylindrical projections.
- The inverse distance weighting query introduced additional methods, including kriging.
- Query cleanup did not remove every embedded query label.
- Some transformed queries contained potentially distracting concepts.

Generated queries were preserved without manual correction during evaluation.

### 21.4. Preliminary Retrieval Results

Q042 had previously returned zero relevant passages across all five retrieval configurations.

Hybrid V5 retrieved a relevant passage from Fundamentals of GIS, PDF page 49, explaining how spatial queries can identify geographic features within a specified distance.

The passage was retrieved at rank 2.

| Metric | Previous configurations | Hybrid V5 |
|---|---:|---:|
| Relevant passages | 0/3 | 1/3 |
| Precision@3 | 0.0000 | 0.3333 |
| MRR@3 | 0.0000 | 0.5000 |

The result demonstrated an improvement for this particular development question. Relative percentage improvement is undefined because the previous metric values were zero.

Two irrelevant passages remained in the final retrieval results, suggesting that candidate ranking continued to represent a potential bottleneck.

### 21.5. Evaluation Dataset

The experiment retained the existing 18 development questions and relevance criteria.

| Annotation statistic | Value |
|---|---:|
| Development questions | 18 |
| Retrieval configurations | 6 |
| Unique question-passage pairs | 118 |
| Reused annotations | 117 |
| Newly annotated pairs | 1 |
| Newly relevant pairs | 1 |
| Total relevant pairs | 91 |
| Total irrelevant pairs | 27 |
| Annotation completion | 100% |

The held-out dataset was not processed during this experiment.

### 21.6. Quantitative Results

| Retrieval configuration | Precision@3 | MRR@3 | Relevant | Irrelevant |
|---|---:|---:|---:|---:|
| Semantic baseline | 0.7407 | 0.8056 | 40 | 14 |
| Hybrid V1 | 0.7778 | 0.9167 | 42 | 12 |
| Hybrid V2 | 0.8148 | 0.8889 | 44 | 10 |
| Hybrid V3 | 0.8148 | 0.9167 | 44 | 10 |
| Hybrid V4 | 0.8148 | 0.9167 | 44 | 10 |
| Hybrid V5 | 0.8333 | 0.9444 | 45 | 9 |

Relative improvements:

| Comparison | Precision@3 | MRR@3 |
|---|---:|---:|
| V5 vs. semantic baseline | +12.50% | +17.24% |
| V5 vs. Hybrid V1 | +7.14% | +3.03% |
| V5 vs. Hybrid V2 | +2.27% | +6.25% |
| V5 vs. Hybrid V3 | +2.27% | +3.03% |
| V5 vs. Hybrid V4 | +2.27% | +3.03% |

Hybrid V5 achieved the highest measured Precision@3 and MRR@3 among the evaluated configurations.

### 21.7. Per-Question Analysis

Compared with Hybrid V3:

- Improved Precision@3: 1 question.
- Unchanged Precision@3: 17 questions.
- Degraded Precision@3: 0 questions.

The improvement occurred for Q042, which concerns identifying buildings within a specified distance of a river.

The aggregate improvement therefore depended on a single development question. Generalization to previously unseen questions remains unverified.

### 21.8. Business Value and Irrelevant Context Reduction

The semantic baseline retrieved 14 irrelevant passages across 54 retrieval positions.

Hybrid V5 reduced this number to 9.

Relative reduction:

(14 - 9) / 14 × 100 = 35.71%

Reducing irrelevant context is valuable because it may improve the quality of information supplied to the language model and reduce distractions during answer generation.

However, irrelevant passage reduction is mathematically related to Precision@3 and does not independently demonstrate improved answer accuracy.

It is reported as a supporting business-oriented indicator rather than a replacement for the predefined primary evaluation metrics.

### 21.9. Preliminary Latency Results

| Metric | Hybrid V4 | Hybrid V5 |
|---|---:|---:|
| Average retrieval latency | 3.37 s | 4.46 s |
| Minimum retrieval latency | 1.79 s | 2.62 s |
| Maximum retrieval latency | 5.89 s | 13.22 s |
| Total retrieval time | 60.64 s | 80.34 s |

The observed average latency increased by approximately 32%.

The first V5 query required 13.22 seconds, potentially reflecting language model initialization or warm-up effects.

These measurements were collected during separate single-run experiments. Model residency and warm-up conditions were not explicitly controlled.

Consequently, the observed difference cannot establish a reliable computational performance comparison.

### 21.10. Metric Ceiling Analysis

The semantic baseline achieved Precision@3 of 0.7407 and MRR@3 of 0.8056.

Because both metrics are bounded by 1.0, their maximum possible relative improvements are constrained by the initial baseline.

| Metric | Maximum theoretical relative improvement |
|---|---:|
| Precision@3 | 35.00% |
| MRR@3 | 24.14% |

Achieving a 30% relative improvement in Precision@3 requires at least 52 relevant passages out of 54 retrieval positions on the development dataset.

Achieving a 30% relative improvement in MRR@3 is mathematically impossible on this dataset.

This ceiling effect represents an important consideration when selecting evaluation metrics for systems with relatively strong initial performance.

The original baseline and evaluation dataset will remain unchanged.

### 21.11. Limitations

- Step-back Prompting, Few-shot Prompting and output cleanup were introduced together.
- Their individual contributions were not isolated.
- Aggregate improvements depended on one development question.
- Some generated queries introduced incorrect or unrelated terminology.
- Cross-encoder reranking continued to use only the original question.
- Relevance annotations were AI-assisted rather than independently validated by multiple human experts.
- Repeated-run stability has not yet been established.
- Held-out performance remains unmeasured.
- Final answer quality has not yet been evaluated.

### 21.12. Experiment Conclusion

Experiment 5 demonstrated a modest improvement in retrieval quality compared with the previous configurations.

Hybrid V5 achieved:

- Precision@3: 0.8333.
- MRR@3: 0.9444.
- Relative Precision@3 improvement: 12.50%.
- Relative MRR@3 improvement: 17.24%.
- Relative reduction in irrelevant passages: 35.71%.

Hybrid V5 becomes the preferred configuration based on measured development retrieval quality, subject to computational performance and held-out validation.

The predefined 30% primary metric improvement target remains unmet.

### 21.13. Next Experiment — Dual-Query Cross-Encoder Reranking

The next experiment will investigate whether reranking candidate passages against both the original question and the Step-back query improves the final selection of relevant passages.

The hypothesis is that combining relevance rankings from both query representations may preserve the original user intent while improving recognition of passages explaining the underlying GIS methodology.

The existing candidate retrieval configuration, knowledge base, development dataset and evaluation metrics will remain unchanged.

Potential disadvantages include increased computational cost and the promotion of overly general passages.

## 22. Experiment 6 — Dual-Query Cross-Encoder Reranking (Hybrid V6)

### 22.1. Research Hypothesis

Experiment 5 demonstrated that Step-back Prompting could improve candidate retrieval for practical GIS questions.

However, the cross-encoder reranker continued to evaluate candidate passages exclusively against the original user question.

The hypothesis for Experiment 6 was that evaluating passages against both the original question and its Step-back representation could improve the recognition of passages explaining the underlying GIS methodology while preserving the original user intent.

### 22.2. Implementation

Hybrid V6 was implemented in `hybrid_search_v6.py`.

The existing Hybrid V5 candidate retrieval architecture was retained. The cross-encoder evaluated each candidate passage against both query representations.

Two independent relevance rankings were produced and combined using weighted Reciprocal Rank Fusion.

Configuration:

- Original question weight: 0.6
- Step-back query weight: 0.4
- RRF constant: 60
- Semantic candidate depth: 10 per query
- BM25 candidate depth: 10 per query
- Cross-encoder: `cross-encoder/ms-marco-MiniLM-L6-v2`
- Final retrieval depth: 3

The combined relevance score was calculated as:

Combined score = 0.6 / (60 + original rank) + 0.4 / (60 + Step-back rank)

Rank-based fusion was selected because raw cross-encoder scores generated for different queries may not be directly comparable.

The weights were selected heuristically before evaluation to prioritize the original user intent. No weight optimization was performed.

### 22.3. Preliminary Retrieval Analysis

The initial test used development question Q042:

*How can I identify buildings located within 500 meters of a river?*

Hybrid V6 promoted the relevant distance-based spatial query passage from rank 2 to rank 1.

It also retrieved an additional relevant passage from Handbook on Geographic Information Systems and Digital Mapping, PDF page 139, describing buffer operations and spatial queries involving proximity to rivers.

| Metric | Hybrid V5 | Hybrid V6 |
|---|---:|---:|
| Relevant passages | 1/3 | 2/3 |
| Precision@3 | 0.3333 | 0.6667 |
| MRR@3 | 0.5000 | 1.0000 |

Both metrics improved by 100% relative to Hybrid V5 for this individual development question.

This preliminary result supported the research hypothesis but did not establish an aggregate improvement.

### 22.4. Experimental Consistency

All 18 generated Step-back queries were identical between the recorded Hybrid V5 and Hybrid V6 evaluation runs.

No query transformation differences were observed.

The primary intentional experimental change was therefore the reranking strategy.

The knowledge base, embedding model, BM25 configuration, candidate retrieval depth, relevance criteria and final retrieval depth remained unchanged.

### 22.5. Evaluation Dataset

| Annotation statistic | Value |
|---|---:|
| Development questions | 18 |
| Retrieval configurations | 7 |
| Unique question-passage pairs | 124 |
| Reused annotations | 118 |
| Newly annotated pairs | 6 |
| Newly relevant pairs | 4 |
| Newly irrelevant pairs | 2 |
| Total relevant pairs | 95 |
| Total irrelevant pairs | 29 |
| Annotation completion | 100% |

No held-out questions were processed during this experiment.

### 22.6. Quantitative Results

| Retrieval configuration | Precision@3 | MRR@3 | Relevant | Irrelevant |
|---|---:|---:|---:|---:|
| Semantic baseline | 0.7407 | 0.8056 | 40 | 14 |
| Hybrid V1 | 0.7778 | 0.9167 | 42 | 12 |
| Hybrid V2 | 0.8148 | 0.8889 | 44 | 10 |
| Hybrid V3 | 0.8148 | 0.9167 | 44 | 10 |
| Hybrid V4 | 0.8148 | 0.9167 | 44 | 10 |
| Hybrid V5 | 0.8333 | 0.9444 | 45 | 9 |
| Hybrid V6 | 0.8333 | 0.9444 | 45 | 9 |

Relative improvements:

| Comparison | Precision@3 | MRR@3 |
|---|---:|---:|
| V6 vs. semantic baseline | +12.50% | +17.24% |
| V6 vs. Hybrid V1 | +7.14% | +3.03% |
| V6 vs. Hybrid V2 | +2.27% | +6.25% |
| V6 vs. Hybrid V3 | +2.27% | +3.03% |
| V6 vs. Hybrid V4 | +2.27% | +3.03% |
| V6 vs. Hybrid V5 | 0.00% | 0.00% |

Hybrid V6 achieved the same aggregate retrieval quality as Hybrid V5.

### 22.7. Per-Question Error Analysis

Compared with Hybrid V5:

- Improved Precision@3: 1 question.
- Unchanged Precision@3: 16 questions.
- Degraded Precision@3: 1 question.

| Question | V5 Precision@3 | V6 Precision@3 |
|---|---:|---:|
| Q042 — River proximity analysis | 0.3333 | 0.6667 |
| Q018 — WGS 84 definition | 1.0000 | 0.6667 |

For Q042, dual-query reranking successfully promoted a relevant passage describing buffer operations.

For Q018, the Step-back query omitted the specific WGS 84 identifier. Hybrid V6 promoted a passage describing general datum transformation procedures that did not sufficiently explain WGS 84.

The results suggest that query abstraction can benefit practical application questions while potentially introducing semantic drift for questions requiring precise technical terminology.

The improvement for Q042 was offset by the degradation for Q018.

### 22.8. Computational Performance

| Metric | Hybrid V5 | Hybrid V6 |
|---|---:|---:|
| Average retrieval latency | 4.46 s | 4.43 s |
| Minimum retrieval latency | 2.62 s | 3.01 s |
| Maximum retrieval latency | 13.22 s | 8.63 s |
| Total retrieval time | 80.34 s | 79.73 s |

The observed average latency was approximately equal.

However, Hybrid V6 performs additional cross-encoder evaluations when the original and Step-back queries differ.

The first V5 query also exhibited substantially higher latency than the first V6 query.

Because model warm-up and residency conditions were not controlled, these single-run measurements cannot establish computational equivalence or a reliable latency improvement.

### 22.9. Experiment Limitations

- The fusion weights were selected heuristically.
- Alternative fusion weights were not evaluated.
- Query abstraction introduced semantic drift for some technical questions.
- Improvements were limited to individual development questions.
- The aggregate primary metrics did not improve relative to Hybrid V5.
- Relevance annotations were AI-assisted.
- Computational performance was measured in separate single-run experiments.
- Held-out generalization and repeated-run stability remain unverified.

### 22.10. Experiment Conclusion

Dual-query cross-encoder reranking demonstrated potential benefits for practical GIS questions but did not improve aggregate retrieval performance.

Hybrid V6 achieved the same Precision@3 and MRR@3 as Hybrid V5 while introducing additional computational work and architectural complexity.

Consequently, Hybrid V6 was not selected for the final system.

## 23. Final Retrieval Architecture Selection

### 23.1. Summary of Development Experiments

Six retrieval enhancement experiments were conducted:

1. Hybrid semantic and BM25 retrieval.
2. BM25 stopword removal.
3. Cross-encoder reranking.
4. LLM-based query rewriting.
5. Step-back Prompting.
6. Dual-query cross-encoder reranking.

Both successful and unsuccessful experiments were retained in the research report to document the iterative optimization process.

### 23.2. Selected Configuration

Hybrid V5 was selected as the final retrieval configuration based on the development evaluation.

The selection criteria were:

- Highest measured Precision@3.
- Highest measured MRR@3.
- Lower architectural complexity than Hybrid V6.
- Fewer cross-encoder evaluations than Hybrid V6.
- Demonstrated improvement for practical GIS questions.

Hybrid V5 combines semantic retrieval, BM25 with stopword removal, Step-back Prompting, Reciprocal Rank Fusion and cross-encoder reranking.

### 23.3. Measured Development Improvements

| Metric | Baseline | Selected configuration | Relative improvement |
|---|---:|---:|---:|
| Precision@3 | 0.7407 | 0.8333 | +12.50% |
| MRR@3 | 0.8056 | 0.9444 | +17.24% |
| Irrelevant passages | 14 | 9 | 35.71% reduction |

The reduction in irrelevant passages represents a supporting business-oriented metric associated with the quality of context supplied to the language model.

It was introduced during development and is mathematically related to Precision@3. It does not independently demonstrate improved answer accuracy.

The predefined 30% relative improvement target has not been achieved for either primary metric on the development dataset.

### 23.4. Configuration Freeze

Further retrieval architecture optimization will stop before held-out evaluation.

Hybrid V5 will be compared against the original semantic baseline using the existing held-out dataset.

The original questions, knowledge base, relevance criteria, retrieval depth and primary evaluation metrics will remain unchanged.

The supporting irrelevant context reduction metric will also be reported.

The final validation will include repeated retrieval runs, ranking stability, controlled latency measurements and analysis of per-question performance.

Newly retrieved passages will be annotated before calculating held-out metrics.

No retrieval configuration will be selected or modified based on held-out performance.

### 23.5. Research Status

The development phase is complete.

The remaining work includes:

- Repeated-run stability testing.
- Held-out retrieval evaluation.
- Controlled latency comparison.
- Integration of Hybrid V5 into the GeoAssist application.
- Qualitative evaluation of generated answers.
- Final research conclusions and submission preparation.

## 24. Repeated-Run Stability and Computational Performance

### 24.1. Research Objective

The development experiments demonstrated improvements in retrieval quality. However, the initial evaluations were based on individual retrieval runs.

The objective of this experiment was to determine whether the measured improvements could be reproduced across repeated executions under consistent experimental conditions.

The experiment also evaluated retrieval latency and the reproducibility of LLM-generated Step-back queries.

### 24.2. Experimental Methodology

An automated stability evaluation script was implemented in:

`evaluation/test_retrieval_stability.py`

The semantic baseline and the selected Hybrid V5 configuration were evaluated using the same development dataset.

| Parameter | Configuration |
|---|---|
| Development questions | 18 |
| Retrieval configurations | 2 |
| Repetitions | 3 |
| Retrieval depth | 3 |
| Total measured retrieval operations | 108 |
| Model warm-up | Enabled |
| Retrieval method execution order | Alternating |
| Relevance annotations | Existing development annotations |
| Knowledge base | Unchanged |
| Held-out questions | Excluded |

Both retrieval configurations were initialized before the measured runs.

A separate warm-up question was executed and excluded from the evaluation results.

The execution order of the retrieval methods was alternated to reduce systematic timing-order effects.

Retrieval latency was measured using `time.perf_counter()`.

### 24.3. Evaluation Metrics

The following indicators were recorded:

- Precision@3 for each run.
- MRR@3 for each run.
- Mean retrieval quality across repeated runs.
- Sample standard deviation of retrieval quality metrics.
- Exact ranking consistency.
- Passage selection consistency.
- Step-back query consistency.
- Mean, median, minimum and maximum retrieval latency.
- Missing relevance annotations.

Exact ranking consistency required identical retrieved passage identifiers in identical ranking positions across all three runs.

Passage selection consistency required identical sets of retrieved passage identifiers, regardless of ranking order.

### 24.4. Repeated-Run Retrieval Results

| Run | Baseline Precision@3 | V5 Precision@3 | Baseline MRR@3 | V5 MRR@3 |
|---|---:|---:|---:|---:|
| Run 1 | 0.7407 | 0.8333 | 0.8056 | 0.9444 |
| Run 2 | 0.7407 | 0.8333 | 0.8056 | 0.9444 |
| Run 3 | 0.7407 | 0.8333 | 0.8056 | 0.9444 |
| Mean | 0.7407 | 0.8333 | 0.8056 | 0.9444 |
| Standard deviation | 0.0000 | 0.0000 | 0.0000 | 0.0000 |

Both retrieval configurations produced identical evaluation metrics across all three runs.

The previously observed improvements were reproduced:

- Precision@3: +12.50%.
- MRR@3: +17.24%.
- Irrelevant context reduction: 35.71%.

No run-to-run fluctuations in retrieval quality were observed under the tested conditions.

### 24.5. Retrieval Ranking Stability

| Stability indicator | Semantic baseline | Hybrid V5 |
|---|---:|---:|
| Questions with identical rankings | 18/18 | 18


## 25. Final Held-Out Evaluation

### 25.1. Evaluation Objective

The objective of the final held-out evaluation was to determine whether the retrieval improvements observed during development generalize to previously unseen GIS questions.

Hybrid V5 was selected and frozen before the held-out evaluation. No further parameter tuning or retrieval optimization was performed using the held-out dataset.

### 25.2. Evaluation Configuration

- Evaluation subset: held-out
- Number of questions: 32
- Retrieval depth: 3 passages per question
- Retrieval runs: 3
- Baseline: semantic vector retrieval
- Enhanced method: Hybrid V5
- Total measured retrieval operations: 192
- Total retrieved passage occurrences: 576
- Unique question-passage pairs: 146
- Primary metric: Precision@3
- Secondary metric: MRR@3
- Supporting metrics: irrelevant context reduction, retrieval latency and ranking stability

The same knowledge base, retrieval depth and relevance criteria were maintained throughout the evaluation.

### 25.3. Relevance Annotation

The annotation pool was constructed from the union of passages retrieved by the baseline and Hybrid V5 across all three runs.

Passages were presented without identifying the retrieval method or ranking position.

| Annotation status | Count |
|---|---:|
| Total unique question-passage pairs | 146 |
| Relevant | 126 |
| Not relevant | 20 |
| Unreviewed | 0 |
| Annotation completion | 100% |

Relevance judgments were AI-assisted and applied by the researcher through a local annotation interface.

The annotation process therefore represents an AI-assisted relevance assessment rather than an independently validated expert benchmark.

### 25.4. Overall Retrieval Performance

| Metric | Semantic baseline | Hybrid V5 | Relative improvement |
|---|---:|---:|---:|
| Precision@3 | 0.8854 | 0.8958 | +1.18% |
| MRR@3 | 0.9531 | 0.9375 | -1.64% |
| Relevant passage occurrences | 255 | 258 | +1.18% |
| Irrelevant passage occurrences | 33 | 30 | 9.09% reduction |

Hybrid V5 achieved a small improvement in retrieval precision while reducing the number of irrelevant passages.

However, MRR@3 decreased, indicating that the enhanced retrieval method was slightly less effective at placing the first relevant passage at the highest possible ranking position.

The passage occurrence counts include repeated retrievals across all three runs.

### 25.5. Development and Held-Out Comparison

| Metric | Development improvement | Held-out improvement |
|---|---:|---:|
| Precision@3 | +12.50% | +1.18% |
| MRR@3 | +17.24% | -1.64% |
| Irrelevant context reduction | +35.71% | +9.09% |

The improvements observed during development did not fully generalize to the held-out dataset.

Possible contributing factors include differences in question difficulty, the stronger held-out baseline, limited dataset size and development-stage optimization decisions.

The available evidence does not establish the individual contribution of each factor.

### 25.6. Category-Level Performance

| Category | Baseline P@3 | Hybrid V5 P@3 | Baseline MRR@3 | Hybrid V5 MRR@3 |
|---|---:|---:|---:|---:|
| Fundamentals | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Coordinate systems | 0.9444 | 0.9444 | 0.9167 | 1.0000 |
| Spatial analysis | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Terminology | 0.8095 | 0.9048 | 0.9286 | 0.9286 |
| Practical applications | 0.7500 | 0.7083 | 0.9375 | 0.8125 |

The terminology category demonstrated the strongest precision improvement, approximately 11.76% relative to the baseline.

Coordinate systems demonstrated improved MRR@3 without a change in precision.

Fundamentals and spatial analysis already achieved perfect baseline scores under the adopted relevance criteria.

Practical applications demonstrated a decrease in both metrics. This is particularly important because practical GIS problem-solving represents a significant component of GeoAssist's intended business value.

### 25.7. Question-Level Error Analysis

Of the 32 held-out questions:

- 5 demonstrated improved Precision@3.
- 23 remained unchanged.
- 4 demonstrated degraded Precision@3.

Improved questions:

| Question ID | Topic |
|---|---|
| Q019 | Georeferencing |
| Q036 | Nearest-neighbor raster resampling |
| Q037 | Bilinear interpolation |
| Q046 | Land suitability analysis |
| Q049 | Land-use change detection |

Degraded questions:

| Question ID | Topic |
|---|---|
| Q015 | Conformal map projections |
| Q041 | Hospital site selection |
| Q047 | Public service accessibility |
| Q048 | Scanned map conversion |

The results suggest that Hybrid V5 may be particularly useful for certain technical terminology questions.

However, more complex practical questions remain challenging. Some retrieved passages provided useful background information without containing a complete methodological workflow.

For example, passages retrieved for Q048 discussed scanning, digitizing and raster-to-vector conversion but did not explicitly explain the georeferencing process.

Similarly, passages retrieved for Q050 described polygon gaps and overlaps without providing a complete topology validation workflow.

These observations demonstrate that passage relevance alone does not guarantee answer completeness.

### 25.8. Retrieval Stability

Three repeated retrieval runs were conducted within the same initialized application process.

| Stability metric | Semantic baseline | Hybrid V5 |
|---|---:|---:|
| Exact ranking stability | 100% | 100% |
| Passage selection stability | 100% | 100% |
| Precision@3 standard deviation | 0.000000 | 0.000000 |
| MRR@3 standard deviation | 0.000000 | 0.000000 |

Step-back query generation was identical across all runs for 31 of the 32 questions, corresponding to 96.875% query stability.

Although the generated step-back query changed for Q005, the final retrieved passages and ranking remained unchanged.

These results demonstrate observed retrieval repeatability under the tested conditions.

However, repeated runs within one initialized process do not establish reproducibility across independent application restarts, hardware environments or model versions. Zero observed variation also does not establish statistical significance across a broader question population.

### 25.9. Retrieval Latency

| Metric | Semantic baseline | Hybrid V5 |
|---|---:|---:|
| Mean retrieval latency | 0.0148 s | 3.1553 s |
| Median retrieval latency | 0.0132 s | 3.0166 s |

Hybrid V5 introduced approximately 3.14 seconds of additional mean retrieval latency.

The increased computational cost is associated with local LLM-based Step-back query generation, additional semantic and keyword retrieval operations, and cross-encoder reranking.

The measurements exclude model initialization and final answer generation.

The baseline returns passage identifiers, while Hybrid V5 returns richer passage objects. Therefore, the measurements represent the implemented retrieval paths rather than a perfectly isolated comparison of individual algorithms.

The relatively small held-out precision improvement does not clearly justify the additional computational cost for every question type.

### 25.10. Ceiling Effect and Improvement Feasibility

The research initially established a target of at least 30% relative improvement in a selected evaluation metric.

However, Precision@3 and MRR@3 are bounded metrics with a maximum value of 1.0.

The maximum theoretically possible relative improvement is calculated as:

Maximum improvement (%) = ((1.0 - baseline score) / baseline score) × 100

| Metric | Held-out baseline | Maximum theoretical improvement |
|---|---:|---:|
| Precision@3 | 0.8854 | 12.94% |
| MRR@3 | 0.9531 | 4.92% |

Consequently, a 30% relative improvement was mathematically impossible for either predefined metric on the held-out dataset, even if the enhanced retrieval system achieved perfect scores.

This represents a limitation of the initial research design. Metric selection should have been preceded by a baseline feasibility assessment.

The ceiling effect explains the limited improvement potential but does not constitute achievement of the original acceptance criterion.

### 25.11. Acceptance Criteria Assessment

| Acceptance criterion | Result |
|---|---|
| Automated retrieval evaluation | Achieved |
| Consistent evaluation methodology | Achieved |
| Multiple enhancement experiments | Achieved |
| Separate held-out evaluation | Achieved |
| Observed retrieval repeatability | Achieved |
| Positive held-out precision improvement | Achieved |
| Positive held-out MRR improvement | Not achieved |
| At least 30% improvement in a predefined metric | Not achieved |

The original quantitative improvement target was not achieved.

No evaluation metrics were retrospectively replaced, and no held-out questions were removed to improve the reported results.

### 25.12. Business Value Assessment

Hybrid V5 demonstrated a modest improvement in the relevance of retrieved GIS knowledge and reduced irrelevant context by 9.09% on the held-out dataset.

The strongest improvement was observed for terminology-related questions.

However, the enhanced retrieval method introduced additional latency and reduced retrieval performance for practical application questions.

The results do not establish that Hybrid V5 consistently delivers greater business value than semantic retrieval across all GIS use cases.

Further evaluation should investigate whether improvements in retrieval relevance translate into more complete, accurate and properly grounded answers.

### 25.13. Evaluation Limitations

The main limitations of the final evaluation include:

- Relatively small held-out dataset.
- AI-assisted relevance annotations without independent expert validation.
- Binary relevance judgments that do not distinguish partially relevant passages from comprehensive answers.
- High baseline performance and limited improvement potential.
- Evaluation focused on retrieval rather than generated answer quality.
- Potential conceptual overlap between development and held-out questions.
- Repeated measurements within the same initialized process.
- Increased computational cost of advanced retrieval.
- Limited generalizability beyond the selected GIS textbook collection.

### 25.14. Research Findings and Future Directions

The final held-out evaluation demonstrates that increasing retrieval system complexity does not necessarily produce substantial improvements in retrieval quality.

Hybrid V5 improved Precision@3 by 1.18% and reduced irrelevant context by 9.09%, but decreased MRR@3 by 1.64%.

The research also identified an important distinction between retrieving relevant passages and retrieving sufficient evidence to answer practical GIS questions completely.

Potential future research directions include:

- Answer completeness evaluation.
- Citation correctness and source attribution.
- Factual accuracy and faithfulness.
- Adaptive retrieval strategies.
- Question-specific retrieval routing.
- Improved handling of practical GIS workflows.
- Independent expert annotation.
- Evaluation using a larger and more challenging dataset.

Any additional optimization experiment should establish its own baseline, evaluation dataset, metric definitions and acceptance criteria before enhancement testing.

The existing held-out results must remain unchanged and serve as a documented outcome of the original retrieval optimization research.
## 26. Follow-Up Research: Answer Quality Optimization

### 26.1. Research Motivation

The previous retrieval optimization experiments demonstrated that retrieving relevant passages does not necessarily guarantee complete, accurate or properly grounded answers.

The final held-out evaluation identified several practical GIS questions for which retrieved passages provided relevant background information but lacked sufficient methodological details.

This follow-up experiment investigates whether improvements to the answer generation process can deliver greater business value than retrieval optimization alone.

### 26.2. Business Value

For GIS professionals, the quality of generated answers directly affects:

- Time spent searching technical documentation.
- Accuracy of spatial analysis workflows.
- Reliability of technical recommendations.
- Confidence in source references.
- Risk of applying incorrect GIS methods.

Improving answer completeness and citation correctness may reduce the need for manual verification and additional information searches.

### 26.3. Research Hypothesis

A structured answer generation pipeline incorporating evidence extraction and answer verification can improve answer completeness and citation correctness compared with the original single-stage generation pipeline.

This hypothesis will be evaluated experimentally rather than assumed to be correct.

### 26.4. Baseline Architecture

The baseline will use the original GeoAssist answer generation pipeline:

1. Receive the user question.
2. Retrieve the three most relevant passages using semantic vector retrieval.
3. Construct the context and original generation prompt.
4. Generate an answer using Llama 3.2 3B.
5. Return the answer and source references.

The original baseline prompt and generation configuration will be preserved.

### 26.5. Proposed Enhancement

The enhanced pipeline will introduce three stages:

1. Evidence extraction: identify relevant facts,definitions and methodological steps from retrieved passages.

Structured answer generation: organize the extracted evidence into a clear, question-specific answer.

Answer verification: identify unsupported claims, incorrect citations and missing information before producing the final answer.

The enhanced system must explicitly acknowledge insufficient evidence rather than invent missing information.

26.6. Selected Evaluation Metrics

Primary Metric: Answer Completeness

Each evaluation question will have a predefined set of required answer elements.

Answer Completeness = Number of correctly covered required elements / Total number of required elements

A required element will receive credit only when it is correctly represented in the generated answer.

The metric will range from 0 to 1.

Secondary Metric: Citation Correctness

Citation Correctness = Number of correctly supported citation associations / Total number of citation associations

A citation will be considered correct when the referenced passage supports the associated factual claim.

Answers containing factual claims but no citations will receive a citation correctness score of zero.

Citation coverage will also be recorded to prevent high citation correctness scores from concealing uncited claims.

Supporting Metric: Unsupported Claim Rate

Unsupported Claim Rate = Number of unsupported factual claims / Total number of factual claims

A lower unsupported claim rate indicates stronger grounding in the retrieved evidence.

Answers without factual claims will be reported separately rather than automatically treated as perfectly grounded.

Supporting Metric: Answer Latency

Answer latency measures the elapsed time required to produce the final answer after retrieval.

This metric will help assess the computational cost of the enhanced generation pipeline.

26.7. Evaluation Dataset

A new dataset containing 20 GIS questions will be prepared.

Subset

Questions

Purpose

Development

8

Baseline assessment and enhancement development

Held-out

12

Final independent question evaluation

Total

20

Answer quality evaluation

The dataset will include conceptual questions and practical GIS workflows.

Questions will not duplicate the original retrieval evaluation questions.

Required answer elements will be defined before generating baseline or enhanced answers and checked for technical correctness.

The availability of supporting evidence in retrieved passages will be assessed separately from answer completeness.

26.8. Controlled Experimental Conditions

The following components will remain consistent between the baseline and enhanced pipelines:

Knowledge base.

Embedding model.

Semantic retrieval method.

Retrieval depth.

Retrieved context for each question.

Local language model.

Evaluation questions.

Required answer elements.

Evaluation criteria.

Final answer length limit.

Only the answer generation process will be modified.

Any additional LLM calls and computational costs introduced by the enhancement will be documented.

26.9. Evaluation Methodology

The experiment will follow these stages:

Prepare and freeze the evaluation questions and required answer elements.

Establish the development and held-out subsets.

Generate baseline answers for the development subset.

Evaluate baseline answer quality.

Assess the mathematical feasibility of the improvement target.

Implement the proposed generation enhancement.

Evaluate the enhanced pipeline using the same development questions.

Analyze results and unsuccessful cases.

Freeze the final enhanced configuration.

Evaluate both pipelines on the held-out subset.

Document results, limitations and conclusions.

Three repeated generation runs will be used to assess observed metric variability.

Evaluation will use structured scoring, AI-assisted assessment and researcher verification. Where possible, answer assessment will be blinded to the generation method.

26.10. Acceptance Criteria

The primary research objective is to achieve at least 30% relative improvement in answer completeness or citation correctness on the held-out dataset, exceeding observed run-to-run fluctuations.

Relative improvement (%) = ((Enhanced score - Baseline score) / Baseline score) × 100

Before implementing the enhancement, the maximum theoretical improvement will be calculated using the development baseline.

For a metric bounded between 0 and 1, a baseline above approximately 0.7692 makes a 30% relative improvement mathematically impossible.

Development baseline feasibility does not guarantee equivalent improvement potential on the held-out dataset.

The enhancement should also avoid materially increasing unsupported factual claims.

Additional latency will be evaluated as a quality-performance trade-off.

26.11. Research Integrity

This follow-up experiment is separate from the completed retrieval optimization research.

The previous experimental results and conclusions will remain unchanged.

Evaluation criteria will not be retrospectively modified to manufacture a successful outcome.

Held-out questions will not be used for enhancement tuning.

26.12. Expected Limitations

Potential limitations include:

Small evaluation dataset.

Limited reasoning capabilities of the local 3B language model.

Subjectivity of answer quality assessment.

AI-assisted evaluation bias.

Incomplete evidence within retrieved passages.

Additional computational cost from multi-stage generation.

Potential ceiling effects in bounded evaluation metrics.

26.13. Experimental Results

Pending baseline evaluation.

26.14. Conclusions

Pending completion of the follow-up experiment.
## 27. Development Evidence Availability Assessment

### 27.1. Objective

Before measuring baseline answer quality, an evidence availability assessment was conducted to determine whether the fixed retrieved context contains sufficient information to answer each development question.

This assessment helps distinguish retrieval limitations from answer generation limitations.

### 27.2. Methodology

The original semantic retrieval pipeline was used to retrieve three passages per question.

The assessment included:

- 8 development questions.
- 24 unique retrieved passages.
- 32 expected answer elements.
- Fixed retrieval depth of 3.
- No held-out questions processed.

Each expected answer element was classified as:

- **Supported:** sufficient direct or reasonably inferable evidence.
- **Partially supported:** relevant but incomplete evidence.
- **Not supported:** insufficient evidence to establish the expected element.

The assessment was AI-assisted. Some classifications involved reasonable domain-specific inference and require researcher verification.

### 27.3. Results

| Question | Supported | Partial | Not supported | Evidence availability |
|---|---:|---:|---:|---:|
| AQ001 | 1 | 2 | 1 | 25.00% |
| AQ002 | 2 | 1 | 1 | 50.00% |
| AQ003 | 3 | 1 | 0 | 75.00% |
| AQ004 | 2 | 1 | 1 | 50.00% |
| AQ005 | 4 | 0 | 0 | 100.00% |
| AQ006 | 2 | 0 | 2 | 50.00% |
| AQ007 | 2 | 2 | 0 | 50.00% |
| AQ008 | 1 | 3 | 0 | 25.00% |
| **Total** | **17** | **10** | **5** | **53.13%** |

Overall evidence distribution:

- Fully supported: 53.13%.
- Partially supported: 31.25%.
- Not supported: 15.63%.

### 27.4. Identified limitations

The assessment identified several recurring retrieval limitations:

1. **Incomplete concept coverage:** retrieved passages explain only some of the concepts requested in a question.
2. **Context redundancy:** multiple retrieved passages contain overlapping information.
3. **Terminology differences:** textbooks sometimes use alternative terminology for GIS operations.
4. **Insufficient methodological detail:** relevant passages provide conceptual explanations without complete practical procedures.
5. **Conceptual ambiguity:** retrieved passages discuss related but distinct GIS operations.

### 27.5. Implications for answer generation

The enhanced generation pipeline should:

- Identify relevant evidence before constructing an answer.
- Combine complementary information from multiple sources.
- Distinguish related but different GIS concepts.
- Associate factual statements with appropriate citations.
- Explicitly acknowledge missing evidence.
- Avoid introducing unsupported information to increase answer completeness.

Both baseline and enhanced generation pipelines will receive identical fixed retrieval contexts to isolate the effect of generation improvements.

### 27.6. Reproducibility

The following files support this assessment:

| File | Purpose |
|---|---|
| `evaluation/answer_quality_questions.json` | Evaluation questions and expected answer elements |
| `evaluation/prepare_answer_quality_context.py` | Fixed context preparation |
| `evaluation/answer_quality_context_dev.local.json` | Retrieved development context |
| `evaluation/inspect_answer_quality_context.py` | Evidence inspection |
| `evaluation/answer_quality_evidence_dev.json` | Structured evidence annotations |

Retrieved textbook passages remain in local evaluation files.

Expected answer elements and evidence annotations must not be included in answer generation prompts.

### 27.7. Conclusion

The development evidence assessment revealed that only 53.13% of expected answer elements were fully supported by the fixed retrieved context.

This indicates that answer quality is constrained by both retrieval effectiveness and generation capability.

Evidence availability is a supporting diagnostic metric, not a measured answer completeness score or an absolute performance ceiling.

The next experiment will measure baseline answer completeness, citation correctness, citation coverage, unsupported claim rate, and generation latency.

The feasibility of achieving the required 30% relative improvement will be assessed after baseline measurements are available. No improvement claim can be made at this stage.

## 28. Baseline Answer Quality Evaluation

### 28.1. Objective

The objective of this experiment was to establish a quantitative baseline for answer generation quality before implementing advanced generation techniques.

Unlike the previous retrieval optimization experiments, this experiment focuses on the ability of the language model to produce complete, accurate, and properly grounded answers using fixed retrieved evidence.

### 28.2. Experimental Configuration

| Parameter | Configuration |
|---|---|
| Language model | Llama 3.2 3B |
| Generation framework | Ollama |
| Retrieval method | Semantic vector search |
| Retrieved passages per question | 3 |
| Development questions | 8 |
| Repetitions | 3 |
| Generated answers | 24 |
| Expected element assessments | 96 |
| Temperature | 0.2 |
| Maximum generated tokens | 256 |
| Requested answer length | 120 words |
| Retrieval context | Fixed |
| Random seed | Not specified |
| Held-out questions processed | 0 |

The original baseline generation prompt and language model configuration were preserved.

### 28.3. Evaluation Methodology

The generated answers were evaluated using AI-assisted semantic annotations.

The evaluation distinguished factual correctness, answer completeness, citation correctness, citation coverage, and grounding in the retrieved evidence.

Each expected answer element received a binary score. Factual claims were segmented into distinct statements, and their supporting evidence and citation associations were assessed individually.

Overall quality metrics were calculated using micro-averaged counts. Completely uncited factual answers received one zero-credit unit in the citation correctness denominator.

An automated Python evaluation script validated the annotation structure, verified the fixed source identifiers, calculated quality metrics, and measured variability across repetitions.

### 28.4. Overall Baseline Results

| Metric | Result |
|---|---:|
| Answer completeness | 40.62% |
| Citation correctness | 41.82% |
| Citation coverage | 86.96% |
| Unsupported claim rate | 21.74% |
| Word limit compliance | 66.67

## 29. Researcher-Reviewed Baseline Evaluation

### 29.1. Annotation Verification

All 24 baseline answers generated across eight development questions and three experimental runs were reviewed using a dedicated Streamlit annotation interface.

The review included:

- Verification of expected answer elements.
- Assessment of factual correctness and grounding.
- Verification of claim-to-source associations.
- Identification of unsupported claims.
- Explicit researcher confirmation of each reviewed answer.

The original AI-assisted annotations were preserved to maintain an audit trail.

### 29.2. Reviewed Baseline Results

| Metric | Original baseline | Reviewed baseline |
|---|---:|---:|
| Answer completeness | 40.62% | 41.67% |
| Citation correctness | 41.82% | 40.91% |
| Citation coverage | 86.96% | 86.96% |
| Unsupported claim rate | 21.74% | 22.83% |
| Word limit compliance | 66.67% | 66.67% |
| Mean generation latency | 20.71 s | 20.71 s |
| Mean answer length | 109.67 words | 109.67 words |

The review resulted in minor annotation corrections without modifying the generated answers, retrieved context, or metric calculation methodology.

### 29.3. Evaluation Counts

- Evaluated answers: 24
- Expected answer elements: 96
- Correctly covered elements: 40
- Identified factual claims: 92
- Unsupported factual claims: 21
- Claims with citations: 80
- Claim-to-source associations: 110
- Correct claim-to-source associations: 45
- Answers complying with the word limit: 16

### 29.4. Baseline Variability

| Metric | Minimum | Maximum | Standard deviation (pp) |
|---|---:|---:|---:|
| Answer completeness | 37.50% | 46.88% | 4.77 |
| Citation correctness | 35.14% | 45.45% | 5.31 |
| Citation coverage | 82.76% | 93.33% | 5.60 |
| Unsupported claim rate | 17.24% | 30.30% | 6.88 |

The observed variability demonstrates that answer generation quality fluctuates between repeated runs, even when the model, generation settings, questions, and retrieved context remain unchanged.

Subsequent improvements must therefore be assessed against both the aggregated baseline and its observed variability.

### 29.5. Updated Optimization Targets

| Metric | Reviewed baseline | Required score for 30% relative improvement | Maximum possible relative improvement |
|---|---:|---:|---:|
| Answer completeness | 41.67% | 54.17% | 140.00% |
| Citation correctness | 40.91% | 53.18% | 144.44% |

Both development targets are mathematically feasible.

The enhanced pipeline should improve answer completeness and citation correctness without materially increasing the unsupported claim rate.

These development targets do not guarantee equivalent improvements on the held-out dataset.

### 29.6. Reproducibility and Audit Trail

The following artifacts were preserved:

- `evaluation/baseline_answer_annotations_dev.json`
- `evaluation/baseline_answer_annotations_review

## 30. Enhanced Answer Generation: Implementation and Preliminary Experiments

### 30.1. Research Objective

The objective of this experiment is to improve answer completeness and citation correctness without changing the underlying retrieval mechanism, knowledge base or language model.

The reviewed development baseline established the following results:

| Metric | Baseline |
|---|---:|
| Answer completeness | 41.67% |
| Citation correctness | 40.91% |
| Citation coverage | 86.96% |
| Unsupported claim rate | 22.83% |
| Word limit compliance | 66.67% |
| Average generation latency | 20.71 s |

The enhanced approach investigates whether decomposing answer generation into specialized stages can improve factual grounding, completeness and citation accuracy.

### 30.2. Enhanced Architecture

The enhanced pipeline consists of three sequential stages:

1. Evidence extraction: identifies relevant facts and missing information from the retrieved passages.
2. Structured answer generation: produces a concise draft using the original passages and extracted evidence.
3. Answer verification: reviews the draft and attempts to correct factual errors, unsupported statements and citations.

The following modules were implemented:

- `evidence_extractor.py`
- `structured_answer_generator.py`
- `answer_verifier.py`
- `enhanced_rag_pipeline.py`

The original RAG pipeline remains unchanged.

### 30.3. Experimental Controls

The following conditions were maintained throughout the experiments:

- Language model: Llama 3.2:3b.
- Temperature: 0.2.
- Maximum generated tokens per LLM call: 256.
- Retrieval method: original semantic retrieval.
- Retrieval depth: three passages.
- Fixed retrieved context for each question.
- Maximum requested final answer length: 120 words.
- No expected answer elements included in generation prompts.

The enhanced configurations use additional LLM calls and therefore have a larger overall computational budget than the baseline.

### 30.4. Preliminary Diagnostic Dataset

Three development questions were selected for diagnostic testing:

| Question ID | Topic | Diagnostic objective |
|---|---|---|
| AQ001 | Coordinate systems | Technical distinctions and conditional statements |
| AQ007 | Vector overlay operations | Completeness and accurate operation definitions |
| AQ008 | Thematic classification | Explanation quality and citation correctness |

These questions were deliberately selected to investigate known generation difficulties.

The diagnostic tests were not intended to establish statistically reliable improvements or generalization performance.

### 30.5. Evidence Extraction V1

The initial evidence extraction module instructed the language model to identify relevant facts, preserve technical distinctions, attach source references and identify missing information.

Observed results:

| Question | Extraction latency |
|---|---:|
| AQ001 | 36.95 s |
| AQ007 | 42.20 s |
| AQ008 | 35.34 s |
| Mean | 38.16 s |

Identified limitations included irrelevant evidence, inconsistent citation formatting, incomplete extraction and truncated output.

The AQ007 response ended mid-sentence, potentially due to the generation token limit.

### 30.6. Evidence Extraction V2

The extraction prompt was revised to improve focus and reduce unnecessary output.

The changes included:

- A maximum of six concise factual statements.
- A requested output length below 150 words.
- Explicit citation formatting.
- Exclusion of irrelevant background information.
- Identification of essential knowledge gaps.
- Instructions against unsupported generalizations.

| Metric | V1 | V2 |
|---|---:|---:|
| Average extraction latency | 38.16 s | 34.81 s |
| Visibly truncated responses | 1/3 | 0/3 |

The second version eliminated visible truncation in the diagnostic run and recovered additional relevant evidence for AQ008.

However, citation omission and incorrect technical generalizations remained possible.

V2 was retained for subsequent experiments.

### 30.7. Structured Answer Generation V1

The structured generation module was designed to produce answers using both the original retrieved passages and extracted evidence.

The initial prompt included instructions for comparisons, workflows, factual grounding, citation accuracy and completeness.

| Question | Total latency | Word count | Within 120 words |
|---|---:|---:|---|
| AQ001 | 81.63 s | 207 | No |
| AQ007 | 65.27 s | 145 | No |
| AQ008 | 84.05 s | 213 | No |
| Mean | 76.98 s | 188.33 | — |

The results revealed several problems:

- Excessively long answers.
- Unrequested practical workflows.
- Repetition of information.
- Two visibly truncated answers.
- Propagation of errors from extracted evidence.

A possible explanation is that the small language model interpreted multiple conditional formatting instructions as simultaneous output requirements.

This hypothesis was not independently verified.

### 30.8. Structured Answer Generation V2

The generation prompt was simplified to encourage direct answers, avoid repetition and explicitly prohibit unrequested practical steps.

The requested answer length was reduced to 60–100 words while maintaining the original maximum of 120 words.

| Question | Total latency | Word count | Within 120 words |
|---|---:|---:|---|
| AQ001 | 77.19 s | 85 | Yes |
| AQ007 | 62.83 s | 67 | Yes |
| AQ008 | 60.45 s | 44 | Yes |
| Mean | 66.82 s | 65.33 | — |

All three answers complied with the requested maximum length.

Compared with V1, the observed average latency decreased by approximately 13.2%.

Nevertheless, concise answers sometimes omitted important explanations, and citation accuracy remained inconsistent.

V2 was retained for further evaluation.

### 30.9. Answer Verification V1

The verification module was introduced to correct factual errors, remove unsupported claims, recover missing relevant information and improve citations.

The first version requested a corrected answer of approximately 80–100 words.

| Question | Total latency | Final word count |
|---|---:|---:|
| AQ001 | 86.22 s | 58 |
| AQ007 | 64.82 s | 82 |
| AQ008 | 99.92 s | 87 |
| Mean | 83.66 s | 75.67 |

All final answers complied with the maximum requested length.

However, the verification stage introduced several problems:

- Removal of existing citations.
- Failure to correct some technical errors.
- Introduction of potentially unsupported generalizations.
- Additional generation latency.

All three draft answers contained source references, whereas only one of the three final answers retained source references.

This demonstrated that an additional LLM-based verification stage does not necessarily improve factual grounding.

### 30.10. Answer Verification V2

The verification prompt was revised to emphasize minimal editing instead of complete answer rewriting.

The revised instructions focused on:

- Preserving correct and relevant information.
- Correcting factual errors.
- Preserving valid citations.
- Correcting missing or incorrect citations.
- Avoiding unsupported external knowledge.
- Maintaining the maximum answer length.

| Question | Total latency | Final word count |
|---|---:|---:|
| AQ001 | 104.18 s | 85 |
| AQ007 | 83.79 s | 77 |
| AQ008 | 84.13 s | 75 |
| Mean | 90.70 s | 79.00 |

All three final answers contained identifiable source references and complied with the maximum requested answer length.

However, citation formatting remained inconsistent, and some answers lacked important technical explanations.

The presence of source references does not establish their correctness.

### 30.11. Summary of Preliminary Experiments

| Configuration | Average latency | Average answer length | Word limit compliance |
|---|---:|---:|---:|
| Original baseline | 20.71 s | 109.67 | 66.67% |
| Two-stage V1 | 76.98 s | 188.33 | 0% |
| Two-stage V2 | 66.82 s | 65.33 | 100% |
| Three-stage V1 | 83.66 s | 75.67 | 100% |
| Three-stage V2 | 90.70 s | 79.00 | 100% |

The preliminary experiments demonstrated improved control over answer length following prompt simplification.

However, no formal improvement in answer completeness or citation correctness has yet been established.

The latest three-stage configuration exhibited approximately 4.38 times the average generation latency of the original baseline.

These comparisons are indicative because the baseline statistics were calculated from 24 answers, whereas each preliminary enhanced experiment contained three answers.

### 30.12. Research Findings

The preliminary experiments identified several important limitations of multi-stage generation:

1. Errors introduced during evidence extraction can propagate into subsequent stages.
2. Complex prompts may reduce instruction-following reliability in small language models.
3. Shorter answers are not necessarily more complete.
4. LLM-based verification may remove correct information or introduce new errors.
5. Citation presence, citation formatting and citation correctness are distinct properties.
6. Additional generation stages introduce substantial computational costs.
7. Architectural complexity does not guarantee improved answer quality.

### 30.13. Configuration Selection for Formal Development Evaluation

Further individual prompt optimization was stopped to reduce the risk of overfitting to the three diagnostic questions.

Two enhanced configurations will be evaluated:

| Configuration | Architecture | LLM calls |
|---|---|---:|
| Baseline | Original single-stage generation | 1 |
| Enhanced A | Evidence extraction V2 + structured generation V2 | 2 |
| Enhanced B | Evidence extraction V2 + structured generation V2 + verification V2 | 3 |

The integrated pipeline preserves both intermediate draft answers and final corrected answers.

This allows Enhanced A and Enhanced B to be evaluated using outputs from the same execution, reducing redundant computation and enabling paired comparisons.

Enhanced A latency will include evidence extraction and structured generation only.

Enhanced B latency will include all three stages.

### 30.14. Formal Development Benchmark Plan

The next experiment will evaluate all eight development questions across three repeated generation runs.

Each configuration will therefore contain 24 generated answers.

The evaluation will use the same metrics and annotation criteria established for the reviewed baseline:

- Answer completeness.
- Citation correctness.
- Citation coverage.
- Unsupported claim rate.
- Word limit compliance.
- Generation latency.
- Variation across repeated runs.

The development improvement targets are:

| Primary or secondary metric | Reviewed baseline | Target (+30% relative) |
|---|---:|---:|
| Answer completeness | 41.67% | 54.17% |
| Citation correctness | 40.91% | 53.18% |

The selected configuration should demonstrate meaningful quality improvement without materially increasing unsupported claims.

The final configuration will be selected and frozen before held-out answer generation.

### 30.15. Limitations and Experimental Status

The preliminary experiments have several limitations:

- Only three deliberately selected development questions were used.
- Each diagnostic configuration was tested once per question.
- The language model uses stochastic generation.
- Timing measurements were collected across separate executions.
- The verification module uses the same model as the generation modules.
- Word limits and citation formatting are requested through prompts rather than programmatically enforced.
- Preliminary qualitative observations have not undergone formal answer annotation.
- The enhanced configurations use more computational resources than the baseline.

The held-out answer quality dataset remains unevaluated.

The required 30% improvement has not yet been demonstrated. Formal development and held-out evaluation are necessary before drawing conclusions about the effectiveness of the enhanced architecture.

## 31. Batch-Audited Evaluation of Enhanced Answer Generation

### 31.1 Evaluation Objective

The objective of this experiment was to determine whether multi-stage answer generation improves answer completeness, citation correctness, and factual grounding compared with the original single-stage GeoAssist pipeline.

### 31.2 Annotation Audit Methodology

A targeted AI-assisted batch audit was conducted to improve the consistency of the preliminary annotations for Enhanced A and Enhanced B.

The original generated answers and retrieved contexts remained unchanged. Revised annotations were stored separately, preserving the original evaluation results and maintaining an auditable experimental history.

The batch audit was not a complete independent human assessment. Consequently, both enhanced annotation datasets retain the researcher_verified flag set to false.

### 31.3 Experimental Results

Each pipeline was evaluated using eight development questions across three generation runs, producing 24 answers per pipeline.

| Metric | Reviewed Baseline | Enhanced A | Enhanced B |
|---|---:|---:|---:|
| Answer completeness | 41.67% | 45.83% | 45.83% |
| Citation correctness | 40.91% | 39.33% | 44.86% |
| Citation coverage | 86.96% | 77.22% | 88.37% |
| Unsupported claim rate | 22.83% | 22.78% | 25.58% |
| Word limit compliance | 66.67% | 100.00% | 95.83% |
| Mean generation latency | 20.71 s | 45.34 s | 62.90 s |
| Mean word count | 109.67 | 71.08 | 81.33 |

### 31.4 Relative Improvement

Both enhanced pipelines achieved a 10.00% relative improvement in answer completeness.

Enhanced A demonstrated an approximately 3.86% relative decrease in citation correctness, while Enhanced B achieved an approximately 9.65% relative improvement.

Neither configuration achieved the predefined 30% relative improvement target for either primary or secondary quality metric.

### 31.5 Evaluation Variability

| Metric | Baseline SD | Enhanced A SD | Enhanced B SD |
|---|---:|---:|---:|
| Answer completeness | 4.77 pp | 3.61 pp | 1.80 pp |
| Citation correctness | 5.31 pp | 3.99 pp | 4.76 pp |
| Citation coverage | 5.60 pp | 11.75 pp | 8.39 pp |
| Unsupported claim rate | 6.88 pp | 9.76 pp | 2.56 pp |

Enhanced B demonstrated lower observed variability in answer completeness and unsupported claim rate. However, lower variability does not necessarily indicate higher answer quality.

Only three generation runs were conducted. These results describe observed variability and do not establish statistical significance.

### 31.6 Computational Cost

Enhanced A required approximately 2.19 times the baseline generation latency, while Enhanced B required approximately 3.04 times the baseline latency.

The additional verification stage introduced an average processing overhead of 17.56 seconds compared with Enhanced A.

This computational overhead was not accompanied by a corresponding improvement in answer completeness.

### 31.7 Impact of Answer Verification

The verification stage improved citation coverage and eliminated completely uncited factual answers in the evaluated development dataset.

However, it also increased the unsupported claim rate from 22.78% to 25.58%.

These findings indicate that improved citation presentation does not necessarily imply improved factual grounding.

### 31.8 Research Limitations

The baseline annotations were researcher-reviewed with AI assistance, whereas the enhanced annotations underwent a targeted AI-assisted batch audit.

This methodological difference introduces potential evaluation bias and limits the strength of direct comparisons.

Additional limitations include the small development dataset, subjective factual claim segmentation, citation scope interpretation, and the limited reasoning capabilities of the local language model.

The held-out answer quality dataset has not been used for generation, annotation, or optimization.

### 31.9 Experimental Conclusion

Multi-stage answer generation improved answer conciseness and produced modest improvements in completeness. Nevertheless, the observed quality improvements were insufficient to justify the additional computational cost under the predefined acceptance criteria.

Earlier evidence assessment identified only 17 of 32 expected development answer elements as fully supported by the retrieved context. Although this assessment was AI-assisted and does not establish an absolute completeness ceiling, it suggests that insufficient evidence coverage may be a major bottleneck.

### 31.10 Next Optimization Direction

The next experiment will investigate retrieval-level improvements designed specifically to increase the availability of evidence required for complete and factually grounded answers.

Candidate techniques include increased retrieval depth, neighboring chunk expansion, and evidence-oriented hybrid retrieval.

The original baseline, evaluation metrics, and held-out dataset will remain unchanged. Development experiments will be used to select a configuration before final held-out evaluation.

## 32. Retrieval Depth Optimization

### 32.1 Motivation

Previous experiments with multi-stage answer generation demonstrated limited improvements in answer completeness and citation correctness despite substantial increases in generation latency.

The development evidence assessment suggested that insufficient retrieved information was a potential bottleneck. Only 17 of 32 expected answer elements were fully supported by the original Top-3 retrieval configuration.

This experiment investigates whether increasing retrieval depth improves the availability of relevant evidence.

### 32.2 Research Hypothesis

Increasing the number of retrieved passages may provide complementary information that is absent from the highest-ranked passages, thereby improving the potential completeness of generated answers.

However, additional passages may also introduce irrelevant information, redundancy, conflicting evidence, and increased computational overhead.

### 32.3 Experimental Configuration

Three semantic retrieval configurations were compared:

- Top-3: original baseline.
- Top-5: moderate retrieval expansion.
- Top-8: extended retrieval expansion.

The following components remained unchanged:

- Knowledge base and indexed documents.
- Chunking configuration.
- Embedding model.
- ChromaDB vector database.
- Semantic retrieval method.
- Development questions.
- Expected answer elements.

Eight development questions were used. The held-out dataset remained untouched.

### 32.4 Controlled Retrieval Methodology

For each development question, eight passages were retrieved using the original semantic search function.

The Top-3 and Top-5 configurations were constructed from the corresponding prefixes of the Top-8 ranking.

The original Top-3 ranking was preserved for all eight development questions, ensuring that retrieval depth was the only intentionally modified retrieval variable.

The experiment produced 64 retrieved passage occurrences, including 40 additional occurrences compared with the original baseline.

### 32.5 Evidence Coverage Metric

Evidence coverage was defined as the proportion of expected answer elements that were fully supported by the retrieved context.

Evidence Coverage = Fully Supported Elements / Total Expected Elements

## 33. Enhanced C: Extended Context Answer Generation

### 33.1 Objective

Following the retrieval depth optimization experiment, Enhanced C was developed to investigate whether increased evidence coverage translates into improved generated answer quality.

The previous diagnostic experiment demonstrated a 35.29% relative improvement in evidence coverage when increasing semantic retrieval depth from three to eight passages.

### 33.2 Experimental Configuration

Enhanced C retained the original single-stage answer generation architecture while increasing semantic retrieval depth to eight passages.

The following parameters remained unchanged:

- Language model: Llama 3.2 3B.
- Temperature: 0.2.
- Maximum output tokens: 256.
- Requested answer length: 120 words.
- Original generation prompt.
- One language model call per answer.
- Eight development questions.
- Three generation runs.

The retrieved context was fixed across generation runs. The held-out dataset remained untouched.

### 33.3 Implementation

The following files were created:

- evaluation/generate_enhanced_c_answers.py
- evaluation/enhanced_c_answers_dev.local.json
- evaluation/enhanced_c_answer_annotations_batch_dev.json
- evaluation/enhanced_c_answer_metrics_batch_dev.json

The automated answer quality evaluator was extended to support eight retrieved passages while preserving the existing metric definitions.

All 24 generated answers and 96 expected answer element decisions passed structural validation.

### 33.4 Quantitative Results

| Metric | Baseline | Enhanced C |
|---|---:|---:|
| Answer completeness | 41.67% | 51.04% |
| Citation correctness | 40.91% | 37.78% |
| Citation coverage | 86.96% | 85.96% |
| Unsupported claim rate | 22.83% | 29.82% |
| Word limit compliance | 66.67% | 29.17% |
| Mean generation latency | 20.71 s | 37.96 s |

## 34. Enhanced D — Evidence-Focused Single-Stage Generation

### 34.1 Objective

The objective of Enhanced D was to improve answer completeness while addressing the excessive answer length, unsupported claims, and computational overhead observed in previous experiments.

### 34.2 Experimental Configuration

Enhanced D retained the retrieval configuration of Enhanced C but introduced an optimized generation prompt.

- Retrieval method: semantic vector search
- Retrieval depth: 8 passages
- Embedding model: all-MiniLM-L6-v2
- Language model: Llama 3.2 3B
- Temperature: 0.2
- Maximum output tokens: 256
- Target answer length: 60–100 words
- Maximum requested answer length: 120 words
- LLM calls per answer: 1
- Development questions: 8
- Repeated runs: 3
- Total generated answers: 24

### 34.3 Enhancement Strategy

The optimized prompt instructed the language model to:

- Address every component of the question.
- Select directly relevant evidence.
- Combine complementary information from retrieved passages.
- Preserve technical distinctions and conditions.
- Provide claim-level citations.
- Acknowledge conflicting or insufficient evidence.
- Avoid unsupported information and unnecessary repetition.

The expected answer elements were not included in the generation prompt.

### 34.4 Quantitative Results

| Metric | Baseline | Enhanced D | Relative change |
|---|---:|---:|---:|
| Answer completeness | 41.67% | 56.25% | +35.00% |
| Citation correctness | 40.91% | 34.27% | -16.23% |
| Citation coverage | 86.96% | 55.95% | -35.65% |
| Unsupported claim rate | 22.83% | 20.24% | -11.34% |
| Word limit compliance | 66.67% | 91.67% | +37.50% |
| Mean generation latency | 20.71 s | 26.03 s | +25.69% |
| Mean word count | 109.67 | 81.83 | -25.38% |

Enhanced D achieved the highest measured answer completeness among all evaluated development configurations.

### 34.5 Evaluation Counts

| Indicator | Count |
|---|---:|
| Evaluated answers | 24 |
| Expected answer elements | 96 |
| Correctly covered elements | 54 |
| Factual claims | 84 |
| Cited claims | 47 |
| Unsupported claims | 17 |
| Citation associations | 134 |
| Supported citation associations | 49 |
| Adjusted citation denominator | 143 |
| Completely uncited factual answers | 9 |
| Word-limit-compliant answers | 22 |

### 34.6 Results Across Repeated Runs

| Metric | Run 1 | Run 2 | Run 3 |
|---|---:|---:|---:|
| Answer completeness | 53.12% | 53.12% | 62.50% |
| Citation correctness | 42.00% | 26.19% | 33.33% |
| Citation coverage | 58.62% | 55.56% | 53.57% |
| Unsupported claim rate | 27.59% | 18.52% | 14.29% |
| Word limit compliance | 87.50% | 100.00% | 87.50% |
| Mean generation latency | 49.28 s | 14.18 s | 14.64 s |

### 34.7 Improvement Relative to Observed Variability

The baseline answer completeness was 41.67%, while Enhanced D achieved 56.25%, representing an absolute improvement of 14.58 percentage points and a relative improvement of 35%.

| Indicator | Baseline | Enhanced D |
|---|---:|---:|
| Minimum completeness | 37.50% | 53.12% |
| Maximum completeness | 46.88% | 62.50% |
| Standard deviation | 4.77 pp | 5.41 pp |

The observed improvement exceeded the standard deviation of both configurations. Additionally, the completeness ranges did not overlap across the three observed runs.

These results provide preliminary evidence that the improvement exceeds ordinary generation variability under the tested conditions. However, the limited number of runs does not establish statistical significance.

### 34.8 Comparison of All Answer Quality Experiments

| Configuration | Completeness | Citation correctness | Unsupported claims | Latency |
|---|---:|---:|---:|---:|
| Baseline | 41.67% | 40.91% | 22.83% | 20.71 s |
| Enhanced A | 45.83% | 39.33% | 22.78% | 45.34 s |
| Enhanced B | 45.83% | 44.86% | 25.58% | 62.90 s |
| Enhanced C | 51.04% | 37.78% | 29.82% | 37.96 s |
| Enhanced D | 56.25% | 34.27% | 20.24% | 26.03 s |

The experiments demonstrate that increasing pipeline complexity does not necessarily improve overall answer quality. The combination of increased retrieval depth and optimized single-stage generation produced the strongest measured completeness improvement with comparatively modest computational overhead.

### 34.9 Qualitative Findings

Enhanced D produced shorter and more focused answers than Enhanced C. Nevertheless, several persistent technical problems were identified:

- Incomplete explanations of coordinate system assignment.
- Confusion between spatial joins and attribute joins.
- Inconsistent descriptions of vector clipping operations.
- Missing or incorrectly associated citations.
- Incomplete explanations of practical GIS workflows.

These findings demonstrate that prompt optimization alone cannot eliminate all errors originating from retrieval limitations, ambiguous source material, and language model capabilities.

### 34.10 Limitations

The development results must be interpreted cautiously:

- The development dataset contains only eight questions.
- Only three generation runs were performed.
- Enhanced D annotations were AI-assisted and were not researcher-verified.
- The baseline and enhanced configurations received different levels of annotation review.
- The evaluator validates annotation structure and calculates metrics but does not independently establish factual correctness.
- Citation correctness and citation coverage deteriorated.
- Generation latency varied substantially between runs, and the cause was not independently established.
- The individual contributions of retrieval depth and prompt optimization are not fully isolated in the baseline-to-Enhanced-D comparison.

Therefore, the observed 35% improvement is a provisional development result rather than confirmation of the final research objective.

### 34.11 Final Configuration Selection

Enhanced D was selected for held-out evaluation based on the following considerations:

1. Highest measured development answer completeness.
2. Provisional achievement of the 30% relative completeness improvement target.
3. Reduced unsupported claim rate.
4. Improved word limit compliance.
5. Lower generation latency than the other enhanced answer-generation configurations.
6. Simple single-stage architecture requiring no additional language model calls.

The deterioration in citation quality remains an important trade-off and prevents claiming an unconditional improvement in overall system quality.

### 34.12 Configuration Freeze

The development optimization phase is concluded.

The selected Enhanced D configuration is frozen before accessing the held-out answer quality dataset. No further prompt tuning, retrieval-depth adjustment, model changes, or modification of evaluation criteria will be performed based on held-out results.

The final evaluation will compare the original baseline against Enhanced D using:

- 12 previously unused held-out answer quality questions.
- Three generation runs per configuration.
- Identical underlying knowledge base and language model.
- Fixed, nested retrieval contexts.
- The same expected answer elements and evaluation metrics.
- A consistent annotation and review procedure for both configurations.

The final acceptance criterion remains at least 30% relative improvement in a predefined primary or secondary quality metric, exceeding observed generation variability, without materially increasing the unsupported claim rate.

Whether this criterion is satisfied will be determined by the held-out evaluation.