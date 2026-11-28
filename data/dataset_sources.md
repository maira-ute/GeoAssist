
# GeoAssist — Dataset Documentation

## 1. Dataset Overview

The GeoAssist knowledge base consists of seven GIS textbooks covering theoretical foundations, spatial analysis, geographic data models, coordinate systems, cartography, and practical GIS applications.

The dataset provides domain-specific knowledge for the Retrieval-Augmented Generation (RAG) system.

### Dataset Statistics

| Metric | Value |
|---|---:|
| Source documents | 7 |
| Total PDF pages | 2288 |
| Generated text chunks | 6099 |
| Indexed documents | 6099 |
| Primary language | English |
| Source format | PDF |
| Processed format | JSON |
| Embedding dimensions | 384 |
| Vector database | ChromaDB |

## 2. Source Document Inventory

| Document ID | Filename | Title | Author / Editor | Year | PDF Pages | Chunks |
|---|---|---|---|---:|---:|---:|
| gisbook | gisbook.pdf | Introduction to GIS | Víctor Olaya | 2018 | 138 | 284 |
| gisbook1 | gisbook1.pdf | Principles of Geographic Information Systems | Otto Huisman and Rolf A. de By | 2009 | 540 | 1033 |
| gisbook2 | gisbook2.pdf | Fundamentals of GIS: Applications with ArcGIS | Franz Pucha-Cofrep et al. | 2018 | 80 | 174 |
| gisbook3 | gisbook3.pdf | GIS for Dummies | Michael N. DeMers | 2009 | 388 | 1059 |
| gisbook5 | gisbook5.pdf | Fundamentals of GIS | Ranju Joshi Pandey | 2021 | 153 | 448 |
| gisbook6 | gisbook6.pdf | Handbook on Geographic Information Systems and Digital Mapping | United Nations Statistics Division | 2000 | 205 | 1010 |
| gisbook7 | gisbook7.pdf | GIS Fundamentals: A First Text on Geographic Information Systems | Paul Bolstad | 2016 | 784 | 2091 |
| **Total** | | | | | **2288** | **6099** |

## 3. Source Selection Criteria

The documents were selected based on the following criteria:

- Relevance to GIS professionals and students.
- Coverage of fundamental GIS concepts.
- Coverage of spatial analysis and geographic data processing.
- Combination of theoretical and practical knowledge.
- Availability in PDF format.
- Suitability for text extraction and semantic retrieval.
- Diversity of authors and educational perspectives.

## 4. Knowledge Categories

| Category | Example topics |
|---|---|
| GIS fundamentals | GIS concepts, components, applications |
| Spatial data models | Raster, vector, attributes, topology |
| Coordinate systems | Geographic coordinates, projections, datums |
| Spatial analysis | Buffering, overlay, proximity, suitability analysis |
| Geoprocessing | Spatial data transformation and processing |
| Cartography | Map design, visualization, classification |
| Geographic databases | Spatial data storage and management |
| Remote sensing | Geographic imagery and raster information |
| GIS software | ArcGIS and general GIS applications |
| Applied GIS | Urban planning, environmental analysis, infrastructure |

These categories describe the overall subject coverage of the dataset rather than individual chunk-level labels.

## 5. Dataset Preparation

The dataset preparation pipeline is implemented in `prepare_all_books.py`.

### Text Extraction

PyMuPDF extracts text from each PDF page. Page boundaries are preserved to support source attribution.

### Text Cleaning

Extracted text is processed using:

- Unicode NFKC normalization.
- Repair of words split across lines.
- Whitespace normalization.
- Removal of empty text passages.

### Text Chunking

The extracted text is divided into overlapping chunks.

| Parameter | Value |
|---|---:|
| Chunk size | 150 words |
| Chunk overlap | 30 words |
| Minimum chunk length | 20 words |

Overlapping chunks help preserve context between consecutive passages.

Short passages containing fewer than 20 words are excluded to reduce uninformative content.

### Metadata Annotation

Each chunk is associated with document-level and page-level metadata to support source identification and traceability.

### Dataset Output

The processed dataset is saved as:

`data/processed/gis_all_chunks.json`

The final dataset contains 6099 annotated text chunks.

## 6. Metadata Schema

Each dataset record contains a unique identifier, extracted text, and a metadata object.

| Field | Data type | Description |
|---|---|---|
| id | String | Unique chunk identifier |
| text | String | Extracted text passage |
| metadata.document_id | String | Unique source document identifier |
| metadata.source_file | String | Original PDF filename |
| metadata.title | String | Source document title |
| metadata.author | String | Author or editor |
| metadata.year | Integer | Publication year |
| metadata.page_number | Integer | PDF page number |
| metadata.language | String | Document language |
| metadata.license | String | License or reuse status |

### Example Record

The following illustrative example demonstrates the dataset structure.

```json
{
  "id": "gisbook_p47_c1",
  "text": "Example GIS text passage...",
  "metadata": {
    "document_id": "gisbook",
    "source_file": "gisbook.pdf",
    "title": "Introduction to GIS",
    "author": "Víctor Olaya",
    "year": 2018,
    "page_number": 47,
    "language": "English",
    "license": "Creative Commons Attribution"
  }
}
```

### Unique Identifier Format

`document_id_pPAGE_cCHUNK`

This naming convention prevents identifier collisions between textbooks and supports source traceability.

Page numbers refer to PDF page positions, which may differ from printed textbook page numbers.

## 7. Embedding Generation

Text embeddings are generated using Sentence Transformers.

| Parameter | Value |
|---|---|
| Model | all-MiniLM-L6-v2 |
| Vector dimensions | 384 |
| Normalization | Enabled |
| Ingestion batch size | 100 |

The same embedding model is used for both document chunks and user questions.

## 8. Vector Database

The ingestion process is implemented in `ingest_all_books.py`.

Each database record contains:

- Unique chunk identifier.
- Original extracted text.
- Vector embedding.
- Source metadata.

### Database Configuration

| Parameter | Value |
|---|---|
| Database engine | ChromaDB |
| Storage type | Local persistent database |
| Database directory | data/chroma_db_expanded |
| Collection name | gis_knowledge |
| Stored documents | 6099 |

The final document count was verified after ingestion.

## 9. Retrieval and Source Attribution

For each user question, GeoAssist retrieves the three closest text passages from the vector database.

The retrieved passages and their metadata are included in the augmented LLM prompt.

The application displays:

- Generated answer.
- Inline source references when produced by the LLM.
- Source document titles.
- Authors or editors.
- PDF page numbers.

This allows users to locate the original source material and verify the generated information.

Retrieved references do not guarantee that every generated claim is correctly supported.

## 10. Dataset Quality and Limitations

- Textbooks were published between 2000 and 2021.
- Recent GIS software features may not be covered.
- Some textbooks contain overlapping subject matter.
- PDF extraction may introduce formatting artifacts.
- Images, diagrams, and maps are not interpreted.
- Scanned pages without extractable text are skipped.
- Tables and mathematical formulas may not be extracted correctly.
- Fixed-size chunks may split sentences or concepts.
- Short useful passages may be excluded.
- The embedding model may truncate long token sequences.
- The dataset has not undergone exhaustive manual validation.
- Chunk-level topical classification is not implemented.
- Generated source citations are not independently validated.

## 11. Copyright and Responsible Use

The source textbooks have different copyright and licensing conditions.

Source attribution is preserved through document metadata and page-level references.

Redistribution and repository access must comply with the applicable permissions and license conditions.

Generated JSON datasets and vector databases are excluded from version control and can be recreated using the provided preparation and ingestion scripts.

## 12. Dataset Reproduction

Ensure that the seven authorized source PDFs are available in:

`data/source_books/`

Prepare the dataset:

```powershell
.\.venv\Scripts\python.exe prepare_all_books.py
```

Generate embeddings and populate the vector database:

```powershell
.\.venv\Scripts\python.exe ingest_all_books.py
```

### Expected Results

When running the scripts with the same seven source files and a fresh database:

| Metric | Expected result |
|---|---:|
| Processed textbooks | 7 |
| Source PDF pages | 2288 |
| Generated text chunks | 6099 |
| Stored database documents | 6099 |

## 13. Future Improvements

- Add current official GIS software documentation.
- Expand ArcGIS Pro knowledge coverage.
- Introduce semantic chunking.
- Add topic-level metadata.
- Implement duplicate detection.
- Improve PDF table extraction.
- Support OCR for scanned documents.
- Introduce multilingual source materials.
- Create a manually validated GIS question-and-answer benchmark.
- Improve retrieval relevance and citation validation.

## 14. Conclusion

The GeoAssist dataset provides a specialized GIS knowledge base for a local Retrieval-Augmented Generation application.

The combination of seven textbooks, 6099 annotated text chunks, normalized embeddings, and page-level source metadata supports semantic retrieval and context-based GIS question answering.
