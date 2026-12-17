
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent

PROCESSED_FOLDER = ROOT / "data/processed"

OUTPUT_PATH = (
    PROCESSED_FOLDER / "gis_enriched_chunks.json"
)

DATASETS = [
    {
        "filename": "gis_all_chunks.json",
        "source_group": "gis_textbooks",
        "expected_count": 6099,
    },
    {
        "filename": "qgis_chunks_v2.json",
        "source_group": "qgis_documentation",
        "expected_count": 584,
    },
    {
        "filename": "arcgis_chunks.json",
        "source_group": "arcgis_educational_notes",
        "expected_count": 324,
    },
]

all_chunks = []
seen_ids = set()

print("=" * 65)
print("KNOWLEDGE BASE ENRICHMENT")
print("=" * 65)

for dataset in DATASETS:

    path = PROCESSED_FOLDER / dataset["filename"]

    if not path.exists():
        raise FileNotFoundError(path)

    chunks = json.loads(
        path.read_text(encoding="utf-8-sig")
    )

    if not isinstance(chunks, list):
        raise ValueError(
            f"Expected a list in {path.name}"
        )

    if len(chunks) != dataset["expected_count"]:
        raise ValueError(
            f"Unexpected chunk count in {path.name}: "
            f"{len(chunks)}"
        )

    for chunk in chunks:

        required_fields = [
            "id",
            "text",
            "metadata"
        ]

        for field in required_fields:
            if field not in chunk:
                raise ValueError(
                    f"Missing {field} in {path.name}"
                )

        chunk_id = chunk["id"]

        if not isinstance(chunk_id, str) or not chunk_id.strip():
            raise ValueError(
                f"Invalid chunk ID in {path.name}"
            )

        if chunk_id in seen_ids:
            raise ValueError(
                f"Duplicate chunk ID: {chunk_id}"
            )

        if (
            not isinstance(chunk["text"], str)
            or not chunk["text"].strip()
        ):
            raise ValueError(
                f"Empty or invalid chunk: {chunk_id}"
            )

        if not isinstance(chunk["metadata"], dict):
            raise ValueError(
                f"Invalid metadata: {chunk_id}"
            )

        metadata = dict(chunk["metadata"])

        metadata["source_group"] = (
            dataset["source_group"]
        )

        metadata.setdefault(
            "source_type",
            "gis_textbook"
        )

        if not metadata.get("title"):
            raise ValueError(
                f"Missing source title: {chunk_id}"
            )

        for key, value in metadata.items():

            if not isinstance(
                value,
                (str, int, float, bool)
            ):
                raise ValueError(
                    f"Unsupported metadata value: "
                    f"{chunk_id}, {key}"
                )

        combined_chunk = {
            "id": chunk_id,
            "text": chunk["text"],
            "metadata": metadata
        }

        all_chunks.append(combined_chunk)
        seen_ids.add(chunk_id)

    print(f"\nDataset: {dataset['filename']}")
    print(f"Source group: {dataset['source_group']}")
    print(f"Chunks loaded: {len(chunks)}")


# Final validation

expected_total = sum(
    dataset["expected_count"]
    for dataset in DATASETS
)

if len(all_chunks) != expected_total:
    raise ValueError(
        "Combined chunk count does not match"
    )

source_counts = Counter(
    chunk["metadata"]["source_group"]
    for chunk in all_chunks
)

baseline_count = source_counts["gis_textbooks"]

additional_count = (
    len(all_chunks) - baseline_count
)

increase_percent = (
    additional_count / baseline_count * 100
)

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
print("ENRICHMENT SUMMARY")
print("=" * 65)

for source, count in source_counts.items():
    print(f"{source}: {count}")

print(f"\nOriginal chunks: {baseline_count}")
print(f"Additional chunks: {additional_count}")
print(f"Total enriched chunks: {len(all_chunks)}")

print(
    f"Knowledge base increase: "
    f"{increase_percent:.2f}%"
)

print("Duplicate IDs: 0")
print("Empty chunks: 0")
print("Metadata validation: PASSED")
print("Original datasets: UNCHANGED")

print(f"\nOutput saved to: {OUTPUT_PATH}")

print("\nKNOWLEDGE BASE COMBINATION COMPLETED")
