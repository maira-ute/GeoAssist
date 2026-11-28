
# 🌍 GeoAssist — AI Assistant for GIS Analysts

## 1. Project Overview

GeoAssist is a local AI-powered knowledge assistant designed for Geographic Information Systems (GIS) professionals, researchers, and students.

The application uses Retrieval-Augmented Generation (RAG) to answer GIS-related questions by retrieving relevant information from a curated collection of GIS textbooks and generating context-based responses with source references.

The project was developed as part of the AI for Software Development course.

## 2. Main Idea and Objectives

GIS professionals frequently need to consult textbooks, technical documentation, and educational resources to find information about spatial analysis, geographic data models, coordinate systems, cartography, and geoprocessing.

GeoAssist aims to simplify this process by providing a single conversational interface for accessing GIS knowledge.

### Project objectives

- Develop a domain-specific AI knowledge assistant.
- Implement an end-to-end RAG pipeline.
- Retrieve relevant information from multiple GIS textbooks.
- Generate context-based answers with source references.
- Reduce unsupported AI-generated information.
- Demonstrate the practical application of AI in GIS.
- Run the application locally without paid API services.

## 3. Key Concepts

The project implements the following AI and software development concepts:

- Retrieval-Augmented Generation (RAG)
- Large Language Models (LLMs)
- Text embeddings
- Vector databases
- Semantic similarity search
- Document extraction and preprocessing
- Text chunking
- Metadata annotation
- Prompt engineering
- Context-based answer generation
- Source attribution
- Local AI deployment

## 4. Dataset

The knowledge base consists of seven GIS textbooks covering theoretical concepts and practical applications.

| Source | Author / Editor | Year | PDF Pages | Chunks |
|---|---|---:|---:|---:|
| Introduction to GIS | Víctor Olaya | 2018 | 138 | 284 |
| Principles of Geographic Information Systems | Otto Huisman and Rolf A. de By | 2009 | 540 | 1033 |
| Fundamentals of GIS: Applications with ArcGIS | Franz Pucha-Cofrep et al. | 2018 | 80 | 174 |
| GIS for Dummies | Michael N. DeMers | 2009 | 388 | 1059 |
| Fundamentals of GIS | Ranju Joshi Pandey | 2021 | 153 | 448 |
| Handbook on Geographic Information Systems and Digital Mapping | United Nations Statistics Division | 2000 | 205 | 1010 |
| GIS Fundamentals: A First Text on Geographic Information Systems | Paul Bolstad | 2016 | 784 | 2091 |
| **Total** | | | **2288** | **6099** |

### Dataset topics

- GIS fundamentals
- Raster and vector data models
- Geographic and projected coordinate systems
- Map projections
- Spatial analysis
- Geoprocessing
- Cartography
- Geographic databases
- Remote sensing
- Digital mapping
- GIS applications

### Dataset preparation

The PDF documents are processed using PyMuPDF.

The preprocessing pipeline includes:

1. PDF text extraction.
2. Unicode normalization.
3. Repair of words split across lines.
4. Whitespace normalization.
5. Removal of empty passages.
6. Text chunking.
7. Metadata annotation.
8. JSON dataset generation.

### Chunking configuration

- Chunk size: 150 words
- Chunk overlap: 30 words
- Minimum chunk length: 20 words
- Total generated chunks: 6099

### Metadata

Each text chunk contains:

- Unique chunk ID
- Document ID
- Source filename
- Book title
- Author or editor
- Publication year
- PDF page number
- Language
- License information

Detailed dataset documentation is available in `data/dataset_sources.md`.

The textbooks are used with permission for this educational project. Redistribution and repository access must comply with the applicable permissions and license conditions.

## 5. System Architecture

GeoAssist consists of two main pipelines.

### Dataset ingestion pipeline

```mermaid
flowchart TD
    A[Seven GIS Textbooks] --> B[PDF Text Extraction]
    B --> C[Text Cleaning]
    C --> D[Chunking and Metadata Annotation]
    D --> E[JSON Dataset]
    E --> F[Sentence Transformers]
    F --> G[ChromaDB Vector Database]
```

### RAG question-answering pipeline

```mermaid
flowchart TD
    A[User Question] --> B[Streamlit Interface]
    B --> C[Question Embedding]
    C --> D[ChromaDB Semantic Search]
    D --> E[Top 3 Relevant Passages]
    E --> F[Augmented Prompt]
    F --> G[Ollama - Llama 3.2 3B]
    G --> H[Generated Answer]
    H --> I[Answer and Source References]
```

## 6. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| User interface | Streamlit |
| Vector database | ChromaDB |
| Embedding framework | Sentence Transformers |
| Embedding model | all-MiniLM-L6-v2 |
| Embedding dimensions | 384 |
| PDF processing | PyMuPDF |
| LLM runtime | Ollama |
| Language model | Llama 3.2 3B |
| Dataset format | JSON |
| Development environment | Visual Studio Code |
| Version control | Git and GitHub |

## 7. Technical Implementation

### Embedding client

The application uses the all-MiniLM-L6-v2 model to convert text passages and user questions into normalized 384-dimensional vectors.

### Vector database

ChromaDB is used as a local persistent vector database.

The expanded database contains 6099 documents, their embeddings, and associated metadata.

- Database path: `data/chroma_db_expanded`
- Collection name: `gis_knowledge`
- Ingestion batch size: 100

### Retrieval

For each user question, the application:

1. Generates a question embedding.
2. Searches the vector database.
3. Retrieves the three closest text passages.
4. Extracts their source metadata.
5. Builds an augmented prompt.

### Language model

Llama 3.2 3B runs locally through Ollama.

The model receives the user question, retrieved context, and instructions to generate concise GIS-specific answers with source citations.

The prompt instructs the model to acknowledge insufficient context rather than invent information.

### User interface

The Streamlit interface provides:

- Conversational question-and-answer interface.
- Expandable source references.
- Conversation display history.
- Dynamic knowledge base statistics.
- List of indexed textbooks.
- Clear conversation functionality.

## 8. Project Structure

```text
GeoAssist/
├── app.py
├── embeddings_client.py
├── extract_text.py
├── ingest_all_books.py
├── ingest_dataset.py
├── llm_client.py
├── prepare_all_books.py
├── prepare_dataset.py
├── rag_pipeline.py
├── search_knowledge.py
├── setup_database.py
├── requirements.txt
├── evaluation_report.md
├── README.md
├── .gitignore
└── data/
    ├── source_books/
    ├── dataset_sources.md
    ├── processed/
    ├── chroma_db/
    └── chroma_db_expanded/
```

The original single-document scripts are retained to demonstrate the development process.

Generated datasets and vector databases are excluded from version control and can be recreated using the provided scripts.

## 9. System Requirements

### Software requirements

- Python 3.12
- Git
- Ollama
- Internet connection for initial dependency and model downloads
- Web browser

### Tested hardware

- Intel Core i5-1245U processor
- 16 GB RAM
- Windows operating system

A dedicated GPU is not required for the tested configuration.

## 10. Installation and Setup

### Step 1: Clone the repository

Clone the GeoAssist GitHub repository and open its root directory in Visual Studio Code.

### Step 2: Create a virtual environment

```powershell
py -3.12 -m venv .venv
```

### Step 3: Install Python dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 4: Install Ollama

Download and install Ollama from:

https://ollama.com/download

### Step 5: Download the language model

```powershell
ollama pull llama3.2:3b
```

### Step 6: Prepare the source documents

Ensure that the seven authorized PDF textbooks are available in `data/source_books/` using the following filenames:

- gisbook.pdf
- gisbook1.pdf
- gisbook2.pdf
- gisbook3.pdf
- gisbook5.pdf
- gisbook6.pdf
- gisbook7.pdf

Only enable documents for which appropriate processing permissions are available.

### Step 7: Prepare the dataset

```powershell
.\.venv\Scripts\python.exe prepare_all_books.py
```

This generates the annotated JSON dataset.

### Step 8: Populate the vector database

```powershell
.\.venv\Scripts\python.exe ingest_all_books.py
```

This generates embeddings and creates the expanded ChromaDB database.

### Step 9: Test semantic search

```powershell
.\.venv\Scripts\python.exe search_knowledge.py
```

### Step 10: Test the RAG pipeline

```powershell
.\.venv\Scripts\python.exe rag_pipeline.py
```

### Step 11: Launch the application

Ensure that Ollama is running.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open the local application URL displayed in the terminal.

## 11. Example Questions

- What is the difference between raster and vector data?
- What is buffer analysis in GIS?
- What is the difference between geographic and projected coordinate systems?
- How can GIS be used to identify suitable locations for a new hospital?
- What are the main applications of spatial analysis?

## 12. Project Evaluation

The application was developed and evaluated in two stages.

| Metric | Initial Prototype | Expanded Version |
|---|---:|---:|
| Textbooks | 1 | 7 |
| Source PDF pages | 138 | 2288 |
| Indexed chunks | 288 | 6099 |
| Embedding dimensions | 384 | 384 |
| Retrieved passages | 3 | 3 |
| Average retrieval distance for raster/vector test | 0.8365 | 0.5899 |
| Unique sources retrieved for raster/vector test | 1 | 2 |

The expanded dataset demonstrated improved semantic similarity for the selected raster and vector test question.

Six functional test questions were used to evaluate the expanded application.

Results:

- Passed: 4
- Partially passed: 2
- Completely failed: 0

These results represent a qualitative prototype evaluation rather than a formal accuracy benchmark.

Detailed results are available in `evaluation_report.md`.

## 13. Limitations

- The local 3B language model has limited reasoning capabilities.
- Generated answers may contain factual inaccuracies.
- Source citations are not independently validated.
- The knowledge base contains textbooks published between 2000 and 2021.
- Recent GIS software features may not be covered.
- Fixed-size chunking can split sentences or concepts.
- PDF extraction does not include OCR or image interpretation.
- The retrieval system does not apply a relevance threshold.
- Irrelevant passages may be retrieved for unrelated questions.
- Response generation speed depends on local hardware.
- Conversation history is displayed but is not passed to the model.
- The application does not directly execute GIS tools or geoprocessing operations.

GeoAssist is an educational prototype and should not replace professional verification of GIS information.

## 14. Future Improvements

- Expand the knowledge base with current GIS documentation.
- Integrate official ArcGIS Pro documentation.
- Implement semantic chunking.
- Add retrieval relevance filtering.
- Introduce hybrid keyword and vector search.
- Implement document reranking.
- Improve source citation validation.
- Add conversational memory.
- Support multilingual GIS questions.
- Integrate ArcPy and GIS geoprocessing tools.
- Develop AI-assisted spatial analysis workflows.
- Optimize local model performance.

## 15. Demonstration Video

A short demonstration video will show:

- The application interface.
- The seven-textbook knowledge base.
- GIS question answering.
- Source retrieval and references.
- Practical spatial analysis questions.
- Handling of unrelated questions.

Video link: To be added.

## 16. Conclusion

GeoAssist demonstrates the implementation of a complete local Retrieval-Augmented Generation system for a specialized professional domain.

The project combines document processing, embeddings, semantic search, vector databases, local language models, and an interactive web interface.

It provides a foundation for future development of AI-powered GIS assistants and automated spatial analysis workflows.
