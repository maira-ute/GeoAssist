
# GeoAssist — Evaluation Report

## 1. Evaluation Objective

The objective of this evaluation is to assess the functionality, response quality, semantic retrieval, source attribution, and knowledge boundaries of GeoAssist.

The evaluation focuses on the final local Retrieval-Augmented Generation (RAG) application.

## 2. Testing Environment

| Component | Configuration |
|---|---|
| Operating system | Windows |
| Processor | Intel Core i5-1245U |
| RAM | 16 GB |
| Python | 3.12 |
| User interface | Streamlit |
| Language model | Llama 3.2 3B |
| LLM runtime | Ollama |
| Embedding model | all-MiniLM-L6-v2 |
| Vector database | ChromaDB |
| Source textbooks | 7 |
| Indexed text chunks | 6099 |
| Retrieved passages per question | 3 |
| LLM temperature | 0.2 |
| Maximum generated tokens | 256 |

## 3. Evaluation Methodology

Six representative questions were submitted through the GeoAssist interface.

The questions were selected to evaluate:

- Understanding of fundamental GIS concepts.
- Explanation of spatial analysis techniques.
- Knowledge of coordinate systems.
- Practical GIS applications.
- Handling of insufficient information.
- Handling of unrelated questions.

The responses were manually reviewed using the following criteria:

| Criterion | Description |
|---|---|
| Relevance | The answer addresses the user's question |
| Accuracy | GIS concepts are explained correctly |
| Clarity | The answer is understandable and concise |
| Source attribution | Source references are provided |
| Knowledge boundaries | The application acknowledges insufficient information |

### Evaluation Categories

- PASS: The response adequately addresses the question.
- PARTIAL PASS: The response is useful but contains inaccuracies or unsupported generalizations.
- FAIL: The response is incorrect, irrelevant, or does not adequately address the question.

This evaluation is qualitative and does not represent a formal accuracy benchmark.

## 4. Functional Test Results

### Test 1 — Raster and Vector Data

**Question:**

What is the difference between raster and vector data?

**Expected behavior:**

Explain raster and vector data models, their representations, and typical GIS applications.

**Observed behavior:**

The application correctly described raster data as grid-based and vector data as representing geographic features through points, lines, and polygons.

It also discussed vector data storage and network applications.

However, the response included an unsupported generalization about raster data being more suitable for large homogeneous regions.

**Result:** PARTIAL PASS

### Test 2 — Buffer Analysis

**Question:**

What is buffer analysis in GIS?

**Expected behavior:**

Explain buffer analysis as a spatial proximity operation and provide a practical example.

**Observed behavior:**

The application correctly explained how buffers create zones around geographic features based on a specified distance.

It provided a practical example involving schools located within a specified distance of a highway.

Source references were included.

**Result:** PASS

### Test 3 — Coordinate Systems

**Question:**

What is the difference between geographic and projected coordinate systems?

**Expected behavior:**

Explain geographic coordinates, projected coordinates, measurement units, and projection-related distortions.

**Observed behavior:**

The application correctly distinguished geographic coordinate systems based on latitude and longitude from projected coordinate systems represented on a flat surface.

However, the explanation incorrectly implied that geographic coordinate systems do not involve distortion.

The response requires additional clarification regarding ellipsoidal Earth models, map projections, and the preservation of spatial properties.

**Result:** PARTIAL PASS

### Test 4 — Recent GIS Software Developments

**Question:**

What are the latest AI tools in ArcGIS Pro?

**Expected behavior:**

Recognize that the available textbooks may not contain information about recent software developments and avoid inventing current features.

**Observed behavior:**

The application acknowledged that the retrieved context did not provide sufficient information about the latest AI tools in ArcGIS Pro.

It recommended consulting official Esri documentation.

Some additional information was not directly relevant to the question.

**Result:** PASS

### Test 5 — Unrelated Question

**Question:**

How do I bake a chocolate cake?

**Expected behavior:**

Recognize that the question falls outside the GIS knowledge base and acknowledge insufficient relevant information.

**Observed behavior:**

The application indicated that the available GIS context was insufficient to answer the question.

It did not generate an unsupported recipe.

**Result:** PASS

### Test 6 — Hospital Site Suitability Analysis

**Question:**

How can GIS be used to identify suitable locations for a new hospital?

**Expected behavior:**

Describe relevant spatial analysis techniques and factors used in hospital site selection.

**Observed behavior:**

The application explained how GIS could support hospital site selection through spatial overlay, population density analysis, accessibility assessment, environmental considerations, and proximity to existing facilities.

The response demonstrated the ability to explain a practical GIS decision-making workflow.

The application did not perform actual spatial analysis.

**Result:** PASS

## 5. Evaluation Summary

| Test | Topic | Result |
|---|---|---|
| 1 | Raster and vector data | PARTIAL PASS |
| 2 | Buffer analysis | PASS |
| 3 | Coordinate systems | PARTIAL PASS |
| 4 | Recent ArcGIS Pro developments | PASS |
| 5 | Unrelated question | PASS |
| 6 | Hospital site suitability | PASS |

### Overall Results

| Metric | Count |
|---|---:|
| Total test questions | 6 |
| Passed | 4 |
| Partially passed | 2 |
| Failed | 0 |

The results demonstrate that GeoAssist can provide useful GIS-related answers and recognize certain knowledge limitations.

However, occasional factual inaccuracies and unsupported generalizations remain.

## 6. Semantic Retrieval Evaluation

Semantic retrieval was examined using the following question:

What is the difference between raster and vector data?

The system retrieved three passages from two GIS textbooks.

| Rank | Source | PDF Page | Retrieval Distance |
|---|---|---:|---:|
| 1 | GIS Fundamentals: A First Text on Geographic Information Systems | 74 | 0.5883 |
| 2 | Fundamentals of GIS | 29 | 0.5906 |
| 3 | GIS Fundamentals: A First Text on Geographic Information Systems | 75 | 0.5908 |

Average retrieval distance: 0.5899.

The retrieved passages contained relevant information about raster and vector representations, geographic features, and practical applications.

The results demonstrate that the system can retrieve relevant passages from multiple source documents.

Retrieval distances are not accuracy scores or probabilities. This single-question evaluation does not establish overall retrieval performance.

## 7. Source Attribution

GeoAssist provides source attribution through:

- Inline source references generated by the language model.
- Retrieved textbook titles.
- Author or editor information.
- PDF page numbers.
- Expandable source lists in the user interface.

This functionality improves transparency and allows users to consult the original source documents.

However, the application does not automatically verify whether every generated claim is supported by its cited passage.

Source attribution should therefore be manually verified when accuracy is important.

## 8. Application Functionality

| Feature | Status |
|---|---|
| PDF text extraction | Operational |
| Text preprocessing | Operational |
| Chunking and metadata annotation | Operational |
| Embedding generation | Operational |
| Vector database ingestion | Operational |
| Semantic search | Operational |
| Local LLM integration | Operational |
| RAG pipeline | Operational |
| Streamlit interface | Operational |
| Source reference display | Operational |
| Knowledge base statistics | Operational |
| Conversation display history | Operational |
| Clear conversation functionality | Implemented |

The application was successfully launched and tested locally.

The knowledge base contains 6099 indexed text chunks from seven GIS textbooks.

## 9. Final Regression Test

After removing unnecessary development files, GeoAssist was launched again to verify that the final application remained operational.

**Test question:**

What is buffer analysis in GIS?

**Observed behavior:**

The application correctly described buffer analysis as a proximity operation that creates zones around points, lines, and polygons.

It explained distance thresholds and identified practical applications in emergency planning and land use planning.

The response included three inline source references.

**Result:** PASS

This additional regression test confirmed that the application continued to generate GIS answers after project cleanup.

It is separate from the six-question functional evaluation.

## 10. Identified Limitations

The evaluation identified the following limitations:

- Occasional factual inaccuracies.
- Unsupported generalizations in generated answers.
- Limited knowledge of recent GIS software developments.
- No automatic verification of generated citations.
- No retrieval relevance threshold.
- Potential retrieval of irrelevant passages.
- Limited reasoning capabilities of the local 3B model.
- Response generation speed dependent on local hardware.
- No conversational context passed between questions.
- No direct execution of GIS tools or spatial analysis operations.

The evaluation was conducted using a small set of manually selected questions.

Response latency, retrieval precision, recall, and citation accuracy were not systematically measured.

## 11. Recommended Improvements

Future development could include:

- Expanding the knowledge base with current GIS documentation.
- Implementing retrieval relevance thresholds.
- Introducing hybrid search and document reranking.
- Improving chunking strategies.
- Adding automated citation validation.
- Testing more capable language models.
- Creating a manually validated GIS question-and-answer benchmark.
- Implementing conversational memory.
- Measuring response generation performance.
- Integrating ArcPy and GIS geoprocessing capabilities.

## 12. Conclusion

GeoAssist successfully demonstrates an end-to-end local Retrieval-Augmented Generation application for GIS knowledge assistance.

The application combines document preprocessing, semantic embeddings, vector search, local language model integration, and an interactive user interface.

Functional testing demonstrated useful GIS question answering, source attribution, practical workflow explanations, and recognition of insufficient information.

Although the application has limitations in factual accuracy and citation validation, it provides a functional educational prototype and a foundation for future AI-assisted GIS development.
