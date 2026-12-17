# GeoAssist — Advanced RAG for GIS

GeoAssist is a local retrieval-augmented generation (RAG) assistant for GIS analysts. It answers questions using indexed GIS knowledge and provides source references. This project investigates how retrieval optimization and knowledge base enrichment affect RAG effectiveness for the Advanced RAG assignment.

**Research report:** [advanced_rag_report.md](advanced_rag_report.md)
**Repository:** [Advanced RAG branch](https://github.com/maira-ute/GeoAssist/tree/advanced-rag)

## Application

The Streamlit interface supports two selectable configurations:

| Configuration | Textbooks | QGIS files | ArcGIS notes | Chunks |
|---|---:|---:|---:|---:|
| Baseline | 7 | 0 | 0 | 6,099 |
| Enhanced E (default) | 7 | 12 | 7 | 7,007 |

Both use semantic retrieval with three passages and local answer generation. The interface displays source references, knowledge base statistics and response times. ArcGIS notes are AI-assisted educational material, not official Esri documentation, and remain technically unverified.

## Architecture

```mermaid
flowchart LR
    A[Source documents] --> B[Text extraction and chunking]
    B --> C[MiniLM embeddings]
    C --> D[ChromaDB indexes]
    Q[User question] --> E[Query embedding]
    E --> F[Semantic retrieval: top 3]
    D --> F
    F --> G[Context and prompt]
    G --> H[Ollama Llama 3.2 3B]
    H --> I[Answer and source references]
```

Technology stack: Python 3.12, Streamlit, PyMuPDF, Sentence Transformers (`all-MiniLM-L6-v2`), ChromaDB and Ollama (`llama3.2:3b`). Research variants additionally use BM25 and cross-encoder reranking.

## Installation and launch

The following commands are intended for Windows PowerShell. Install Python 3.12, Git and [Ollama](https://ollama.com/) first.

```powershell
git clone --branch advanced-rag https://github.com/maira-ute/GeoAssist.git
cd GeoAssist
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install rank-bm25 scikit-learn
ollama pull llama3.2:3b
```

Initial model and dependency downloads require internet access. Subsequent retrieval and generation run locally without an API key. Ensure Ollama is running.

### 1. Build the baseline index

Place the authorized textbook PDFs in `data/source_books/`, using the filenames expected by `prepare_all_books.py`. See [dataset sources](data/dataset_sources.md) for textbook details. Do not redistribute copyrighted material without permission.

```powershell
.\.venv\Scripts\python.exe prepare_all_books.py
.\.venv\Scripts\python.exe ingest_all_books.py
```

Expected result: 6,099 chunks in `data/chroma_db_expanded/`.

### 2. Build the enriched index

Obtain the QGIS documentation source repository in a sibling directory and check out the revision used in the experiment:

```powershell
git clone --branch release_3.44 https://github.com/qgis/QGIS-Documentation.git ../QGIS-Documentation
git -C ../QGIS-Documentation checkout b239fc9a2e3bf809dde8562fedcae8b1a7c62416
```

Ensure the seven original educational Markdown files are present in `data/source_docs/arcgis_notes/`. Retain applicable QGIS license and attribution notices.

```powershell
.\.venv\Scripts\python.exe prepare_qgis_docs.py
.\.venv\Scripts\python.exe prepare_arcgis_docs.py
.\.venv\Scripts\python.exe combine_knowledge_chunks.py
.\.venv\Scripts\python.exe ingest_enriched_knowledge.py
```

Expected result: 584 QGIS chunks and 324 ArcGIS notes chunks added to the original 6,099 chunks, producing 7,007 chunks in `data/chroma_db_enriched/`.

### 3. Start the application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open `http://127.0.0.1:8501` and select a knowledge base in the sidebar. Run commands from the project root. The complete setup has not been independently tested on a clean computer.

## Advanced RAG research

The research objective was to achieve at least 30% relative improvement in a valuable evaluation metric beyond observed run-to-run fluctuations.

| Experiment | Approach | Outcome |
|---|---|---|
| Retrieval V1–V6 | Hybrid search, stop-word filtering, reranking, query rewriting and step-back retrieval | Development improvements did not generalize sufficiently to the held-out benchmark. |
| Answer quality A–D | Evidence extraction, structured generation, verification, deeper retrieval and prompt optimization | A reliable 30% answer-quality improvement was not established. |
| Enhanced E | Knowledge base enrichment with QGIS documentation and original educational notes | Largest observed retrieval improvement; selected for the application. |

### Enhanced E evaluation

The enrichment benchmark contains 30 questions across six GIS topic categories. Each configuration was tested three times using the same embedding model, semantic retrieval depth and question embeddings. The primary metric was Precision@3; the secondary metric was MRR@3.

- **Precision@3:** proportion of the three retrieved passages judged relevant.
- **MRR@3:** mean reciprocal rank of the first relevant passage, or zero if none is retrieved.
- **Evidence availability:** proportion of questions with at least one relevant retrieved passage.

| Metric | Baseline | Enhanced E | Relative change |
|---|---:|---:|---:|
| Precision@3 | 23.33% | 47.78% | +104.76% |
| MRR@3 | 28.33% | 66.67% | +135.29% |
| Evidence availability | 30.00% | 70.00% | +133.33% |
| Exact ranking stability | 100% | 100% | Unchanged |
| Mean index query latency | 2.6201 ms | 2.7272 ms | +4.09% |

Results use the revised AI-assisted relevance labels. The evaluation pooled 143 unique question-passage pairs; 36 labels were reassessed and two changed. Both corrections reduced baseline scores. The initial labels also yielded improvements above 30% (Precision@3 +86.96%, MRR@3 +118.18%).

The revised results exceed the numerical target, with no observed metric fluctuation across the three runs. However, the benchmark targets topics covered by the new material, annotations are not independently verified, and the repeated runs do not establish generalization. The numerical result is not conclusive proof of assignment acceptance or production-level answer quality.

### Reproduce the enrichment evaluation

```powershell
.\.venv\Scripts\python.exe evaluation/validate_enrichment_dataset.py
.\.venv\Scripts\python.exe evaluation/collect_enrichment_results.py
.\.venv\Scripts\python.exe evaluation/evaluate_enrichment_revised.py
```

The evaluator requires the saved revised relevance labels and matching retrieved candidate pool. Back up existing evaluation outputs before rerunning the scripts. If retrieval results differ after rebuilding indexes, reassess the affected passages rather than reusing incompatible labels.

Key artifacts:

- [Benchmark questions](evaluation/enrichment_questions.json)
- [Revised relevance labels](evaluation/enrichment_annotations_revised.json)
- [Revised metrics](evaluation/enrichment_metrics_revised.json)
- [Full research report](advanced_rag_report.md)

## Project structure

| Path | Purpose |
|---|---|
| `app.py` | Streamlit interface |
| `rag_pipeline.py`, `enriched_rag_pipeline.py` | Baseline and Enhanced E pipelines |
| `search_knowledge.py`, `search_enriched_knowledge.py` | Semantic retrieval |
| `prepare_*.py`, `combine_knowledge_chunks.py`, `ingest_*.py` | Knowledge base preparation and indexing |
| `evaluation/` | Benchmarks, evaluation scripts, annotations and metrics |
| `data/source_books/` | Authorized textbook inputs |
| `data/source_docs/arcgis_notes/` | Original educational notes |
| `advanced_rag_report.md` | Detailed experimental results and limitations |

Generated indexes, processed passages and local evaluation files remain local. Earlier experimental scripts are retained for research traceability.

## Sources, licensing and limitations

- Textbook attribution and usage information are recorded in [dataset_sources.md](data/dataset_sources.md). Permission to use a textbook does not automatically authorize public redistribution.
- QGIS documentation is attributed to the QGIS Documentation contributors, version 3.44, revision `b239fc9a2e3bf809dde8562fedcae8b1a7c62416`, under the [GNU Free Documentation License 1.3 or later](https://www.gnu.org/licenses/fdl-1.3.html). Consult the original repository's license notices and comply with applicable conditions before redistribution.
- ArcGIS educational notes are original AI-assisted explanations, not official Esri documentation. Technical verification and code execution testing remain outstanding. No Esri documentation was scraped for this expansion.
- GeoAssist may produce incorrect or unsupported answers. Citations do not guarantee factual correctness. It does not execute GIS tools, access live GIS data or provide current web information.
- PDF extraction does not include OCR; documentation preprocessing may omit Sphinx includes and lose table structure. The small local model may mix software terminology or exceed the requested answer length.
