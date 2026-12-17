import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent

PROCESSED_DIR = ROOT / "data" / "processed"

OUTPUT_PATH = ROOT / "data" / "source_docs" / "sources.json"

DATASETS = [
    {
        "path": PROCESSED_DIR / "qgis_chunks_v2.json",
        "source_group": "qgis_documentation",
        "expected_documents": 12,
        "expected_chunks": 584
    },
    {
        "path": PROCESSED_DIR / "arcgis_chunks.json",
        "source_group": "arcgis_educational_notes",
        "expected_documents": 7,
        "expected_chunks": 324
    }
]


def load_json(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    return json.loads(path.read_text(encoding="utf-8"))


def build_manifest():
    manifest = []

    for dataset in DATASETS:
        chunks = load_json(dataset["path"])

        if len(chunks) != dataset["expected_chunks"]:
            raise ValueError(
                f"Unexpected chunk count: {dataset['path']}"
            )

        counts = Counter()
        documents = {}

        for chunk in chunks:
            metadata = chunk["metadata"]
            document_id = metadata["document_id"]

            counts[document_id] += 1

            if document_id not in documents:
                documents[document_id] = metadata

        if len(documents) != dataset["expected_documents"]:
            raise ValueError(
                f"Unexpected document count: {dataset['path']}"
            )

        for document_id, metadata in documents.items():
            entry = {
                "id": document_id,
                "title": metadata["title"],
                "author": metadata.get("author"),
                "source_group": dataset["source_group"],
                "source_type": metadata.get("source_type"),
                "source_file": metadata["source_file"],
                "category": metadata.get("category"),
                "language": metadata.get("language", "en"),
                "chunk_count": counts[document_id],
                "chunking_strategy": metadata.get(
                    "chunking_strategy"
                )
            }

            if dataset["source_group"] == "qgis_documentation":
                entry.update({
                    "version": metadata["version"],
                    "license": metadata["license"],
                    "license_url": metadata["license_url"],
                    "source_url": metadata["source_url"],
                    "git_revision": metadata["git_revision"],
                    "repository": (
                        "https://github.com/qgis/"
                        "QGIS-Documentation"
                    ),
                    "acquisition_method": "official_git_repository",
                    "official_documentation": True,
                    "content_modified": True,
                    "modification_description": (
                        "RST cleaning, text normalization "
                        "and section-aware chunking"
                    ),
                    "review_status": (
                        "preprocessing_checked_not_independently_verified"
                    )
                })

            else:
                entry.update({
                    "acquisition_method": (
                        "original_ai_assisted_educational_notes"
                    ),
                    "official_documentation": False,
                    "review_status": "technically_unverified",
                    "license": "not_explicitly_declared",
                    "description": (
                        "Original AI-assisted educational material. "
                        "Not official Esri documentation. "
                        "Technical verification remains outstanding."
                    )
                })

            manifest.append(entry)

    return manifest


def main():
    manifest = build_manifest()

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_PATH.write_text(
        json.dumps(
            manifest,
            ensure_ascii=False,
            indent=4
        ) + "\n",
        encoding="utf-8"
    )

    print("=" * 60)
    print("SOURCE MANIFEST GENERATED")
    print("=" * 60)

    for dataset in DATASETS:
        group = dataset["source_group"]

        entries = [
            entry for entry in manifest
            if entry["source_group"] == group
        ]

        print(f"\nSource group: {group}")
        print(f"Documents: {len(entries)}")
        print(
            f"Chunks: "
            f"{sum(e['chunk_count'] for e in entries):,}"
        )

        for entry in entries:
            print(
                f"  {entry['title']}: "
                f"{entry['chunk_count']} chunks"
            )

    print("\n" + "-" * 60)
    print(f"Total documents: {len(manifest)}")
    print(
        f"Total additional chunks: "
        f"{sum(e['chunk_count'] for e in manifest):,}"
    )
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()