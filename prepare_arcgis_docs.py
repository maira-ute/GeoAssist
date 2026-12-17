
import json
import re
from pathlib import Path

from sentence_transformers import SentenceTransformer


ROOT = Path(__file__).resolve().parent

SOURCE_FOLDER = ROOT / "data/source_docs/arcgis_notes"

OUTPUT_PATH = ROOT / "data/processed/arcgis_chunks.json"

CHUNK_SIZE = 150
CHUNK_OVERLAP = 30

MODEL_NAME = "all-MiniLM-L6-v2"

DOCUMENTS = {
    "geoprocessing.md": "geoprocessing",
    "geodatabase.md": "geodatabase",
    "coordinate_systems.md": "coordinate_systems",
    "topology_and_data_quality.md": "data_quality",
    "spatial_analysis.md": "spatial_analysis",
    "arcpy_automation.md": "automation",
    "arcgis_enterprise.md": "enterprise_gis",
}


print("Loading embedding tokenizer...")

model = SentenceTransformer(MODEL_NAME)
tokenizer = model.tokenizer
MAX_TOKENS = model.max_seq_length


def count_tokens(text):
    return len(
        tokenizer.encode(
            text,
            add_special_tokens=True,
            truncation=False
        )
    )


def split_sections(text):

    pattern = re.compile(
        r"^##\s+(\d+)\.\s+(.+)$",
        re.MULTILINE
    )

    matches = list(pattern.finditer(text))
    sections = []

    for index, match in enumerate(matches):

        start = match.end()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(text)
        )

        sections.append({
            "number": int(match.group(1)),
            "title": match.group(2).strip(),
            "body": text[start:end].strip()
        })

    return sections


def normalize_prose(text):

    return re.sub(
        r"\s+",
        " ",
        text
    ).strip()


def split_blocks(text):

    pattern = r"(^```[^\n]*\n.*?^```[ \t]*$)"

    parts = re.split(
        pattern,
        text,
        flags=re.MULTILINE | re.DOTALL
    )

    blocks = []

    for part in parts:

        part = part.strip("\n")

        if not part.strip():
            continue

        if part.startswith("```"):

            blocks.append({
                "type": "code",
                "text": part
            })

        else:

            cleaned = normalize_prose(part)

            if cleaned:
                blocks.append({
                    "type": "prose",
                    "text": cleaned
                })

    return blocks


def split_prose(text, prefix):

    words = text.split()
    chunks = []
    start = 0

    available_words = max(
        1,
        CHUNK_SIZE - len(prefix.split())
    )

    while start < len(words):

        end = min(
            start + available_words,
            len(words)
        )

        while end > start:

            candidate = (
                prefix
                + " ".join(words[start:end])
            )

            if count_tokens(candidate) <= MAX_TOKENS:
                break

            end -= 1

        if end == start:
            raise ValueError(
                "Unable to create token-safe chunk"
            )

        chunks.append(candidate)

        if end == len(words):
            break

        start = max(
            start + 1,
            end - CHUNK_OVERLAP
        )

    return chunks


def create_section_chunks(section):

    prefix = (
        f"Section: {section['title']}.\n\n"
    )

    body = section["body"]
    blocks = split_blocks(body)

    contains_code = any(
        block["type"] == "code"
        for block in blocks
    )

    combined = prefix + "\n\n".join(
        block["text"] for block in blocks
    )

    # Keep short sections intact.
    if (
        count_tokens(combined) <= MAX_TOKENS
        and (
            len(combined.split()) <= CHUNK_SIZE
            or contains_code
        )
    ):
        return [combined]

    chunks = []

    for index, block in enumerate(blocks):

        if block["type"] == "prose":

            chunks.extend(
                split_prose(
                    block["text"],
                    prefix
                )
            )

        else:

            code_text = block["text"]

            candidate = prefix + code_text

            if count_tokens(candidate) > MAX_TOKENS:

                raise ValueError(
                    "Code block exceeds embedding limit "
                    f"in section: {section['title']}"
                )

            # Preserve explanatory context before code.
            if index > 0:

                previous = blocks[index - 1]

                if previous["type"] == "prose":

                    words = previous["text"].split()

                    for size in range(
                        min(40, len(words)),
                        0,
                        -1
                    ):

                        context = " ".join(
                            words[-size:]
                        )

                        expanded = (
                            prefix
                            + context
                            + "\n\n"
                            + code_text
                        )

                        if (
                            count_tokens(expanded)
                            <= MAX_TOKENS
                        ):
                            candidate = expanded
                            break

            chunks.append(candidate)

    return chunks


all_chunks = []
total_sections = 0
total_code_chunks = 0

print("\n" + "=" * 65)
print("ARCGIS KNOWLEDGE PREPROCESSING")
print("=" * 65)

print(f"Target chunk size: {CHUNK_SIZE} words")
print(f"Chunk overlap: {CHUNK_OVERLAP} words")
print(f"Embedding token limit: {MAX_TOKENS}")

for filename, category in DOCUMENTS.items():

    path = SOURCE_FOLDER / filename

    if not path.exists():
        raise FileNotFoundError(path)

    text = path.read_text(
        encoding="utf-8-sig"
    )

    document_id = f"arcgis_{path.stem}"

    title_match = re.search(
        r"^#\s+(.+)$",
        text,
        re.MULTILINE
    )

    document_title = (
        title_match.group(1).strip()
        if title_match
        else path.stem
    )

    sections = split_sections(text)

    document_chunks = []
    chunk_number = 0

    for section in sections:

        section_chunks = create_section_chunks(
            section
        )

        for chunk_text in section_chunks:

            chunk_number += 1

            contains_code = "```" in chunk_text

            if contains_code:
                total_code_chunks += 1

            token_count = count_tokens(
                chunk_text
            )

            if token_count > MAX_TOKENS:
                raise ValueError(
                    "Chunk exceeds embedding limit"
                )

            chunk = {
                "id": (
                    f"{document_id}_"
                    f"chunk_{chunk_number:04d}"
                ),
                "text": chunk_text,
                "metadata": {
                    "document_id": document_id,
                    "source_file": filename,
                    "title": document_title,
                    "author": (
                        "GeoAssist AI-assisted "
                        "knowledge notes"
                    ),
                    "source_type": (
                        "ai_assisted_educational_notes"
                    ),
                    "category": category,
                    "language": "en",
                    "section": section["title"],
                    "section_number": section["number"],
                    "chunk_number": chunk_number,
                    "review_status": "unverified",
                    "official_documentation": False,
                    "contains_code": contains_code,
                    "word_count": len(
                        chunk_text.split()
                    ),
                    "token_count": token_count,
                    "chunking_strategy": (
                        "section_aware_code_preserving_v1"
                    )
                }
            }

            document_chunks.append(chunk)

    total_sections += len(sections)
    all_chunks.extend(document_chunks)

    print(f"\nDocument: {filename}")
    print(f"  Sections: {len(sections)}")
    print(f"  Chunks: {len(document_chunks)}")


# Final validation

if total_sections != 324:
    raise ValueError(
        f"Expected 324 sections, found {total_sections}"
    )

if not all_chunks:
    raise ValueError("No chunks generated")

ids = [chunk["id"] for chunk in all_chunks]

if len(ids) != len(set(ids)):
    raise ValueError("Duplicate chunk IDs detected")

word_counts = [
    chunk["metadata"]["word_count"]
    for chunk in all_chunks
]

token_counts = [
    chunk["metadata"]["token_count"]
    for chunk in all_chunks
]

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT_PATH.write_text(
    json.dumps(
        all_chunks,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print("\n" + "=" * 65)
print("PREPROCESSING SUMMARY")
print("=" * 65)

print(f"Documents: {len(DOCUMENTS)}")
print(f"Sections: {total_sections}")
print(f"Total chunks: {len(all_chunks)}")
print(f"Code-containing chunks: {total_code_chunks}")

print(
    f"Average words per chunk: "
    f"{sum(word_counts) / len(word_counts):.2f}"
)

print(f"Minimum words: {min(word_counts)}")
print(f"Maximum words: {max(word_counts)}")

print(
    f"Average tokens per chunk: "
    f"{sum(token_counts) / len(token_counts):.2f}"
)

print(f"Maximum tokens: {max(token_counts)}")
print(f"Embedding token limit: {MAX_TOKENS}")

print("Duplicate IDs: 0")
print("Chunks exceeding token limit: 0")

print(f"\nOutput saved to: {OUTPUT_PATH}")

print("\nPREPROCESSING COMPLETED")
