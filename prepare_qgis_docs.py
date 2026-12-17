
import json
import re
import subprocess
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parent
QGIS_REPO = ROOT.parent / "QGIS-Documentation"

OUTPUT_PATH = (
    ROOT / "data" / "processed" / "qgis_chunks_v2.json"
)

CHUNK_SIZE = 150
CHUNK_OVERLAP = 30

VERSION = "3.44"
LICENSE = "GNU FDL 1.3 or later"

PROCESSING_DIR = "docs/user_manual/processing_algs/qgis"

DOCUMENTS = {
    f"{PROCESSING_DIR}/vectoroverlay.rst":
        ("Vector overlay", "vector_analysis"),

    f"{PROCESSING_DIR}/vectoranalysis.rst":
        ("Vector analysis", "vector_analysis"),

    f"{PROCESSING_DIR}/rasteranalysis.rst":
        ("Raster analysis", "raster_analysis"),

    f"{PROCESSING_DIR}/rasterterrainanalysis.rst":
        ("Raster terrain analysis", "terrain_analysis"),

    f"{PROCESSING_DIR}/networkanalysis.rst":
        ("Network analysis", "network_analysis"),

    f"{PROCESSING_DIR}/vectorgeometry.rst":
        ("Vector geometry", "geometry"),

    f"{PROCESSING_DIR}/interpolation.rst":
        ("Interpolation", "spatial_analysis"),

    f"{PROCESSING_DIR}/rastertools.rst":
        ("Raster tools", "raster_analysis"),

    f"{PROCESSING_DIR}/vectorselection.rst":
        ("Vector selection", "vector_analysis"),

    f"{PROCESSING_DIR}/checkgeometry.rst":
        ("Check geometry", "data_quality"),

    f"{PROCESSING_DIR}/fixgeometry.rst":
        ("Fix geometry", "data_quality"),

    "docs/user_manual/working_with_projections/"
    "working_with_projections.rst":
        ("Working with projections", "coordinate_systems")
}


def get_git_revision():
    return subprocess.check_output(
        ["git", "-C", str(QGIS_REPO), "rev-parse", "HEAD"],
        text=True
    ).strip()


def clean_rst(text):
    text = unicodedata.normalize("NFKC", text)

    # Preserve readable labels from Sphinx references.
    text = re.sub(
        r":[\w:-]+:`([^`<>]+)\s*<[^`>]+>`",
        r"\1",
        text
    )

    text = re.sub(
        r":[\w:-]+:`([^`]+)`",
        r"\1",
        text
    )

    # Remove internal anchors and directive lines.
    text = re.sub(
        r"(?m)^\s*\.\.\s+.*$",
        "",
        text
    )

    # Remove directive options.
    text = re.sub(
        r"(?m)^\s*:[\w-]+:.*$",
        "",
        text
    )

    # Remove heading underline markers.
    text = re.sub(
        r"(?m)^\s*[=\-~.^#*+]{3,}\s*$",
        "",
        text
    )

    # Remove icon substitutions.
    text = re.sub(r"\|[\w-]+\|", "", text)

    # Remove inline formatting while preserving content.
    text = text.replace("**", "")
    text = text.replace("``", "")
    text = text.replace("`", "")

    # Preserve parameter table cells.
    text = re.sub(
        r"(?m)^\s*\*\s*-\s*",
        "\n",
        text
    )

    text = re.sub(
        r"(?m)^\s*-\s+",
        " | ",
        text
    )

    # Normalize whitespace.
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def split_into_sections(raw_text, document_title):
    lines = raw_text.splitlines()

    sections = []
    current_title = document_title
    current_lines = []

    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if i + 1 < len(lines):
            next_line = lines[i + 1].strip()

            is_heading = (
                bool(line)
                and not line.startswith("..")
                and bool(re.fullmatch(r"-{3,}", next_line))
                and len(next_line) >= len(line)
            )

            if is_heading:
                if current_lines:
                    sections.append({
                        "title": current_title,
                        "text": "\n".join(current_lines)
                    })

                current_title = line
                current_lines = []

                i += 2
                continue

        current_lines.append(lines[i])
        i += 1

    if current_lines:
        sections.append({
            "title": current_title,
            "text": "\n".join(current_lines)
        })

    return sections



def create_chunks(text, section_title):
    words = text.split()
    chunks = []

    prefix = f"Section: {section_title}."
    prefix_words = len(prefix.split())

    available_size = CHUNK_SIZE - prefix_words

    if available_size <= CHUNK_OVERLAP:
        raise ValueError("Section title is too long")

    step = available_size - CHUNK_OVERLAP

    for start in range(0, len(words), step):
        end = min(start + available_size, len(words))

        body = " ".join(words[start:end])

        if len(body.split()) >= 20:
            chunks.append(f"{prefix} {body}")

        if end == len(words):
            break

    return chunks


def main():
    if not QGIS_REPO.exists():
        raise FileNotFoundError(
            f"QGIS repository not found: {QGIS_REPO}"
        )

    revision = get_git_revision()

    all_chunks = []
    processed_documents = 0
    missing_documents = 0

    print("Preparing QGIS documentation")
    print(f"Version: {VERSION}")
    print(f"Git revision: {revision}")
    print("-" * 60)

    for relative_path, (title, category) in DOCUMENTS.items():

        file_path = QGIS_REPO / relative_path

        if not file_path.exists():
            print(f"MISSING: {relative_path}")
            missing_documents += 1
            continue


        raw_text = file_path.read_text(encoding="utf-8")
        cleaned_text = clean_rst(raw_text)

        sections = split_into_sections(raw_text, title)

        chunks = []
        chunk_sections = []

        for section in sections:
            section_text = clean_rst(section["text"])

            section_chunks = create_chunks(
                section_text,
                section["title"]
            )

            chunks.extend(section_chunks)

            chunk_sections.extend(
                [section["title"]] * len(section_chunks)
            )


        document_id = f"qgis_{file_path.stem}"

        source_url = (
            "https://github.com/qgis/QGIS-Documentation/"
            f"blob/{revision}/{relative_path}"
        )

        for index, chunk in enumerate(chunks, start=1):

            all_chunks.append({
                "id": f"{document_id}_chunk_{index:04d}",
                "text": chunk,
                "metadata": {
                    "document_id": document_id,
                    "source_file": relative_path,
                    "title": f"QGIS {VERSION}: {title}",
                    "author": "QGIS Documentation contributors",
                    "version": VERSION,
                    "source_type": "official_documentation",
                    "category": category,
                    "language": "en",
                    "license": LICENSE,
                    "license_url": (
                        "https://www.gnu.org/licenses/fdl-1.3.html"
                    ),
                    "source_url": source_url,
                    "git_revision": revision,
                    "chunk_number": index,
                    "section": chunk_sections[index - 1],
                    "chunking_strategy": "section_aware_v2"
                }
            })

        processed_documents += 1

        print(
            f"{title}: "
            f"{len(cleaned_text.split()):,} words | "
            f"{len(chunks):,} chunks"
        )

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_PATH.write_text(
        json.dumps(
            all_chunks,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("\n" + "=" * 60)
    print("QGIS PREPROCESSING COMPLETE")
    print("=" * 60)
    print(f"Documents processed: {processed_documents}")
    print(f"Missing documents: {missing_documents}")
    print(f"Total chunks: {len(all_chunks):,}")
    print(f"Chunk size: {CHUNK_SIZE} words")
    print(f"Chunk overlap: {CHUNK_OVERLAP} words")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
