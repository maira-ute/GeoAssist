
import json
from pathlib import Path

INPUT_PATH = Path(
    "data/processed/arcgis_chunks.json"
)

chunks = json.loads(
    INPUT_PATH.read_text(encoding="utf-8")
)

samples = [
    ("geoprocessing.md", "Clip"),
    ("arcpy_automation.md", "UpdateCursor"),
    ("arcgis_enterprise.md", "Branch versioning"),
]

for filename, section_name in samples:

    matches = [
        chunk for chunk in chunks
        if chunk["metadata"]["source_file"] == filename
        and chunk["metadata"]["section"].lower()
        == section_name.lower()
    ]

    if not matches:
        print(f"\nSection not found: {section_name}")
        continue

    for chunk in matches:

        print("\n" + "=" * 65)
        print(f"CHUNK ID: {chunk['id']}")
        print("=" * 65)

        print("\nCONTENT:\n")
        print(chunk["text"])

        print("\nMETADATA:\n")
        print(
            json.dumps(
                chunk["metadata"],
                indent=2,
                ensure_ascii=False
            )
        )

print("\nINSPECTION COMPLETED")
