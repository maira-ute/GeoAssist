
# 🌍 GeoAssist — AI Assistant for GIS Analysts

## 1. Project Overview

GeoAssist is a local AI-powered knowledge assistant designed for Geographic Information Systems (GIS) professionals, researchers, and students.

The application uses Retrieval-Augmented Generation (RAG) to answer GIS-related questions by retrieving relevant information from a curated collection of GIS textbooks and generating context-based responses with source references.

The project was developed as part of the AI for Software Development course.

## 2. Main Idea and Objectives

GIS professionals frequently need to consult textbooks, technical documentation, and educational resources to find information about spatial analysis, geographic data models, coordinate systems, cartography, and geoprocessing.

GeoAssist simplifies this process by providing a conversational interface for accessing GIS knowledge.

### Project Objectives

- Develop a domain-specific AI knowledge assistant.
- Implement an end-to-end RAG pipeline.
- Retrieve relevant information from GIS textbooks.
- Generate context-based answers with source references.
- Reduce unsupported AI-generated information.
- Demonstrate practical applications of AI in GIS.
- Run the application locally without paid API services.

## 3. Key Concepts

- Retrieval-Augmented Generation (RAG)
- Large Language Models (LLMs)
- Text embeddings
- Vector databases
- Semantic similarity search
- Document preprocessing
- Text chunking
- Metadata annotation
- Prompt engineering
- Context-based answer generation
- Source attribution
- Local AI deployment

## 4. Knowledge Base

The knowledge base consists of seven GIS textbooks covering theoretical concepts and practical applications.

| Metric | Value |
|---|---:|
| GIS textbooks | 7 |
| Total PDF pages | 2288 |
| Annotated text chunks | 6099 |
| Indexed documents | 6099 |
| Embedding dimensions | 384 |
| Primary language | English |

### Source Documents

| Title | Author / Editor | Year |
|---|---|---:|
| Introduction to GIS | Víctor Olaya | 2018 |
| Principles of Geographic Information Systems | Otto Huisman and Rolf A. de By | 2009 |
| Fundamentals of GIS: Applications with ArcGIS | Franz Pucha-Cofrep et al. | 2018 |
| GIS for Dummies | Michael N. DeMers | 2009 |
| Fundamentals of GIS | Ranju Joshi Pandey | 2021 |
| Handbook on Geographic Information Systems and Digital Mapping | United Nations Statistics Division | 2000 |
| GIS Fundamentals: A First Text on Geographic Information Systems | Paul Bolstad | 2016 |

### Knowledge Coverage

- GIS fundamentals
- Raster and vector data models
- Coordinate systems and map projections
- Spatial analysis
- Geoprocessing
- Cartography
- Geographic databases
- Remote sensing
- Digital mapping
- Applied GIS

Detailed source information, preprocessing methodology, metadata schema, and dataset statistics are available in [Dataset Documentation](data/dataset_sources.md).

The textbooks are used with permission for this educational project. Repository access and redistribution must comply with the applicable permissions and license conditions.

## 5. System Architecture

### Dataset Ingestion Pipeline

```mermaid
flowchart TD
    A[GIS Textbooks] --> B[PDF Text Extraction]
    B --> C[Text Cleaning]
    C --> D[Chunking and Metadata Annotation]
    D --> E[JSON Dataset]
    E --> F[Sentence Transformers]
    F --> G[ChromaDB Vector Database]
```

### RAG Question-Answering Pipeline

```mermaid
flowchart TD
    A[User Question] --> B[Streamlit Interface]
    B --> C[Question Embedding]
    C --> D[ChromaDB Semantic Search]
    D --> E[Top 3 Retrieved Passages]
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

### Document Processing

PDF documents are processed using PyMuPDF.

The preprocessing pipeline performs:

- Text extraction.
- Unicode normalization.
- Repair of words split across lines.
- Whitespace normalization.
- Text chunking.
- Metadata annotation.
- JSON dataset generation.

### Chunking Configuration

| Parameter | Value |
|---|---:|
| Chunk size | 150 words |
| Chunk overlap | 30 words |
| Minimum chunk length | 20 words |

Each chunk contains source metadata, including the textbook title, author, publication year, PDF page number, language, and license information.

### Embedding Client

The all-MiniLM-L6-v2 model converts text passages and user questions into normalized 384-dimensional vectors.

The same embedding model is used during document ingestion and question retrieval.

### Vector Database

ChromaDB operates as a local persistent vector database.

| Parameter | Value |
|---|---|
| Database directory | data/chroma_db_expanded |
| Collection name | gis_knowledge |
| Indexed documents | 6099 |
| Ingestion batch size | 100 |

### Retrieval

For each user question, GeoAssist:

1. Generates a question embedding.
2. Searches the vector database.
3. Retrieves the three closest text passages.
4. Extracts their source metadata.
5. Builds an augmented prompt.

### Language Model

Llama 3.2 3B runs locally through Ollama.

The model receives the retrieved context and user question, together with instructions to:

- Generate concise GIS-specific answers.
- Use the provided context.
- Include source references.
- Avoid inventing facts.
- Acknowledge insufficient information.

### User Interface

The Streamlit interface provides:

- Conversational question answering.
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
├── ingest_all_books.py
├── llm_client.py
├── prepare_all_books.py
├── rag_pipeline.py
├── search_knowledge.py
├── requirements.txt
├── evaluation_report.md
├── Readme.md
├── .gitignore
└── data/
    ├── source_books/
    │   ├── gisbook.pdf
    │   ├── gisbook1.pdf
    │   ├── gisbook2.pdf
    │   ├── gisbook3.pdf
    │   ├── gisbook5.pdf
    │   ├── gisbook6.pdf
    │   └── gisbook7.pdf
    ├── dataset_sources.md
    ├── processed/
    │   └── gis_all_chunks.json
    └── chroma_db_expanded/
```

### Main Application Components

| File | Purpose |
|---|---|
| app.py | Streamlit user interface |
| embeddings_client.py | Text embedding generation |
| prepare_all_books.py | PDF extraction, cleaning, chunking, and metadata annotation |
| ingest_all_books.py | Embedding generation and vector database ingestion |
| search_knowledge.py | Semantic similarity search |
| llm_client.py | Communication with the local language model |
| rag_pipeline.py | Integration of retrieval and answer generation |
| requirements.txt | Python dependencies |
| evaluation_report.md | Functional evaluation results |
| dataset_sources.md | Dataset documentation |

Generated datasets, vector databases, Python cache files, and virtual environments are excluded from version control.

## 9. System Requirements

### Software Requirements

- Python 3.12
- Git
- Ollama
- Web browser
- Internet connection for initial dependency and model downloads

### Tested Hardware

- Intel Core i5-1245U processor
- 16 GB RAM
- Windows operating system

The application runs locally without requiring a paid API subscription or API key.

## 10. Installation and Setup

### Step 1: Clone the Repository

Clone the GeoAssist GitHub repository and open its root directory in Visual Studio Code.

### Step 2: Create a Virtual Environment

```powershell
py -3.12 -m venv .venv
```

### Step 3: Install Python Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 4: Install Ollama

Download and install Ollama from:

https://ollama.com/download

### Step 5: Download the Language Model

```powershell
ollama pull llama3.2:3b
```

### Step 6: Verify Source Documents

Ensure that all seven authorized PDF textbooks are available in:

`data/source_books/`

The filenames must match those specified in the project structure.

### Step 7: Prepare the Dataset

```powershell
.\.venv\Scripts\python.exe prepare_all_books.py
```

Expected output:

- Processed textbooks: 7
- Generated text chunks: 6099

### Step 8: Populate the Vector Database

```powershell
.\.venv\Scripts\python.exe ingest_all_books.py
```

Expected output:

- Collection: gis_knowledge
- Stored documents: 6099

The initial embedding model download and database ingestion may take several minutes or longer, depending on hardware and internet connection.

### Step 9: Test Semantic Search

```powershell
.\.venv\Scripts\python.exe search_knowledge.py
```

### Step 10: Test the RAG Pipeline

Ensure Ollama is running.

```powershell
.\.venv\Scripts\python.exe rag_pipeline.py
```

### Step 11: Launch GeoAssist

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open the local application URL displayed in the terminal.

The application sidebar should display:

- Indexed textbooks: 7
- Indexed text chunks: 6099
- RAG mode enabled

## 11. Example Questions

### GIS Fundamentals

- What is the difference between raster and vector data?
- What is the difference between geographic and projected coordinate systems?

### Spatial Analysis

- What is buffer analysis in GIS?
- How can GIS be used to identify suitable locations for a new hospital?

### Knowledge Boundaries

- What are the latest AI tools in ArcGIS Pro?
- How do I bake a chocolate cake?

The last two questions help demonstrate how the application handles information outside its knowledge base.

## 12. Evaluation

GeoAssist was evaluated using six functional test questions covering GIS fundamentals, spatial analysis, practical GIS applications, recent software developments, and unrelated topics.

| Evaluation Result | Count |
|---|---:|
| Test questions | 6 |
| Passed | 4 |
| Partially passed | 2 |
| Failed | 0 |

The application successfully demonstrated:

- Semantic retrieval from multiple GIS textbooks.
- Context-based GIS question answering.
- Generation of source references.
- Handling of unrelated questions.
- Recognition of insufficient knowledge.
- Practical GIS workflow explanations.

Some answers contained minor inaccuracies or unsupported generalizations.

The evaluation represents qualitative functional testing rather than a formal accuracy benchmark.

Detailed results are available in [Evaluation Report](evaluation_report.md).

## 13. Limitations

- The local 3B language model has limited reasoning capabilities.
- Generated answers may contain factual inaccuracies.
- Source citations are not independently validated.
- The textbooks were published between 2000 and 2021.
- Recent GIS software features may not be covered.
- Fixed-size chunking may split sentences or concepts.
- PDF extraction does not include OCR or image interpretation.
- Retrieval does not apply a relevance threshold.
- Irrelevant passages may be retrieved for unrelated questions.
- Response generation speed depends on local hardware.
- Conversation history is displayed but is not passed to the language model.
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

Video link: https://drive.google.com/drive/folders/15FKr47wh0wqi6rm5gKwbuJWy4s6qVIQe?usp=sharing


## 16. Conclusion

GeoAssist demonstrates the implementation of a complete local Retrieval-Augmented Generation system for a specialized professional domain.

The project combines document processing, embeddings, semantic search, vector databases, local language models, and an interactive web interface.

It provides a foundation for future development of AI-powered GIS assistants and automated spatial analysis workflows.
