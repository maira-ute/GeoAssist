
import json
import re
import unicodedata
from pathlib import Path

import pymupdf


# Dataset settings
SOURCE_FOLDER = Path("data/source_books")
OUTPUT_PATH = Path("data/processed/gis_all_chunks.json")

CHUNK_SIZE = 150
CHUNK_OVERLAP = 30


# Metadata for each source book
BOOKS = {
    "gisbook.pdf": {
        "title": "Introduction to GIS",
        "author": "Víctor Olaya",
        "year": 2018,
        "license": "Creative Commons Attribution"
    },
    "gisbook1.pdf": {
        "title": "Principles of Geographic Information Systems",
        "author": "Otto Huisman and Rolf A. de By (editors)",
        "year": 2009,
        "license": "All rights reserved"
    },
    "gisbook2.pdf": {
        "title": "Fundamentals of GIS: Applications with ArcGIS",
        "author": "Franz Pucha-Cofrep et al.",
        "year": 2018,
        "license": "Creative Commons; restrictions require verification"
    },
    "gisbook3.pdf": {
        "title": "GIS for Dummies",
        "author": "Michael N. DeMers",
        "year": 2009,
        "license": "All rights reserved"
    },
    "gisbook5.pdf": {
        "title": "Fundamentals of GIS",
        "author": "Ranju Joshi Pandey (editor)",
        "year": 2021,
        "license": "Reuse permission unverified"
    },
    "gisbook6.pdf": {
        "title": "Handbook on Geographic Information Systems and Digital Mapping",
        "author": "United Nations Statistics Division",
        "year": 2000,
        "license": "Reuse permission unverified"
    },
    "gisbook7.pdf": {
        "title": "GIS Fundamentals: A First Text on Geographic Information Systems",
        "author": "Paul Bolstad",
        "year": 2016,
        "license": "All rights reserved"
    }
}


# Include only books you are authorized to process
ENABLED_BOOKS = [
    "gisbook.pdf",
    "gisbook1.pdf",
    "gisbook2.pdf",
    "gisbook3.pdf",
    "gisbook5.pdf",
    "gisbook6.pdf",
    "gisbook7.pdf"
]

def clean_text(text):

    # Normalize special characters and ligatures
    text = unicodedata.normalize("NFKC", text)

    # Repair words split across lines
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)

    # Remove unnecessary whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def split_into_chunks(text):

    words = text.split()
    chunks = []

    step = CHUNK_SIZE - CHUNK_OVERLAP

    for start in range(0, len(words), step):

        end = start + CHUNK_SIZE
        chunk = " ".join(words[start:end])

        # Skip very short, uninformative chunks
        if len(chunk.split()) >= 20:
            chunks.append(chunk)

        if end >= len(words):
            break

    return chunks


def prepare_all_books():

    records = []

    for filename in ENABLED_BOOKS:

        book_metadata = BOOKS[filename]
        pdf_path = SOURCE_FOLDER / filename
        document_id = pdf_path.stem

        if not pdf_path.exists():
            raise FileNotFoundError(pdf_path)

        print(f"\nProcessing: {book_metadata['title']}")

        book_chunk_count = 0

        with pymupdf.open(pdf_path) as document:

            print("Total pages:", len(document))

            for page_index, page in enumerate(document):

                text = clean_text(page.get_text())

                if not text:
                    continue

                chunks = split_into_chunks(text)

                for chunk_index, chunk in enumerate(chunks):

                    record = {
                        "id": (
                            f"{document_id}_"
                            f"p{page_index + 1}_"
                            f"c{chunk_index + 1}"
                        ),
                        "text": chunk,
                        "metadata": {
                            "document_id": document_id,
                            "source_file": filename,
                            "title": book_metadata["title"],
                            "author": book_metadata["author"],
                            "year": book_metadata["year"],
                            "page_number": page_index + 1,
                            "language": "English",
                            "license": book_metadata["license"]
                        }
                    }

                    records.append(record)
                    book_chunk_count += 1

        print("Generated chunks:", book_chunk_count)

    # Save the combined dataset
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:

        json.dump(
            records,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("\nDataset preparation completed!")
    print("Total books processed:", len(ENABLED_BOOKS))
    print("Total chunks:", len(records))
    print("Output file:", OUTPUT_PATH)


if __name__ == "__main__":
    prepare_all_books()
