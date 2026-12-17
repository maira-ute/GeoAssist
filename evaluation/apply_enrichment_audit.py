
import json
from pathlib import Path
from collections import Counter


FOLDER = Path(__file__).resolve().parent

ANNOTATIONS_PATH = (
    FOLDER / "enrichment_annotations_draft.json"
)

AUDIT_PATH = (
    FOLDER / "enrichment_annotation_audit.json"
)

OUTPUT_PATH = (
    FOLDER / "enrichment_annotations_revised.json"
)


def load_json(path):
    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


annotations = load_json(ANNOTATIONS_PATH)
audit = load_json(AUDIT_PATH)

print("=" * 60)
print("ENRICHMENT ANNOTATION REVISION")
print("=" * 60)


# Build annotation lookup.

lookup = {}
categories = {}

for item in annotations:

    categories[item["id"]] = item["category"]

    for candidate in item["candidates"]:

        key = (
            item["id"],
            candidate["chunk_id"]
        )

        if key in lookup:
            raise ValueError(
                f"Duplicate annotation: {key}"
            )

        lookup[key] = candidate


# Validate the audit before making changes.

seen = set()
corrections = []
agreement_count = 0
category_counts = Counter()

for record in audit["results"]:

    key = (
        record["id"],
        record["chunk_id"]
    )

    if key in seen:
        raise ValueError(
            f"Duplicate audit record: {key}"
        )

    seen.add(key)

    if key not in lookup:
        raise ValueError(
            f"Unknown annotation: {key}"
        )

    original = record["original_relevant"]
    revised = record["audit_relevant"]

    if type(original) is not bool:
        raise ValueError(
            f"Invalid original label: {key}"
        )

    if type(revised) is not bool:
        raise ValueError(
            f"Invalid revised label: {key}"
        )

    if lookup[key]["relevant"] != original:
        raise ValueError(
            f"Original label mismatch: {key}"
        )

    category_counts[categories[key[0]]] += 1

    if original == revised:
        agreement_count += 1

    else:
        corrections.append(record)


sample_size = len(seen)

if sample_size != audit["sample_size"]:
    raise ValueError("Audit sample size mismatch")

if agreement_count != audit["agreement_count"]:
    raise ValueError("Audit agreement count mismatch")


# Apply corrections.

print(f"\nTotal annotations: {len(lookup)}")
print(f"Audited annotations: {sample_size}")
print(f"Agreements: {agreement_count}")

print(
    f"Agreement rate: "
    f"{agreement_count / sample_size * 100:.2f}%"
)

print(f"Corrections: {len(corrections)}")

print("\nAUDIT CATEGORY DISTRIBUTION")

for category, count in sorted(
    category_counts.items()
):
    print(f"  {category}: {count}")

print("\nANNOTATION CHANGES")

for record in corrections:

    key = (
        record["id"],
        record["chunk_id"]
    )

    lookup[key]["relevant"] = (
        record["audit_relevant"]
    )

    print(f"\nQuestion: {record['id']}")
    print(f"Chunk: {record['chunk_id']}")

    print(
        f"Label: {record['original_relevant']} "
        f"-> {record['audit_relevant']}"
    )

    print(f"Reason: {record['reason']}")


# Save separately without modifying the original.

if OUTPUT_PATH.exists():
    raise FileExistsError(
        f"Output already exists: {OUTPUT_PATH}"
    )

temporary_path = OUTPUT_PATH.with_suffix(".tmp")

temporary_path.write_text(
    json.dumps(
        annotations,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

temporary_path.replace(OUTPUT_PATH)


relevant_count = sum(
    candidate["relevant"]
    for candidate in lookup.values()
)

print("\nREVISED ANNOTATION SUMMARY")
print(f"Total: {len(lookup)}")
print(f"Relevant: {relevant_count}")

print(
    f"Irrelevant: "
    f"{len(lookup) - relevant_count}"
)

print(f"\nSaved to: {OUTPUT_PATH}")
print("Original annotations preserved: YES")
print("Independent expert verification: NO")

print("\nANNOTATION REVISION COMPLETED")
