
import re
from pathlib import Path

SOURCE_FOLDER = Path("data/source_docs/arcgis_notes")

EXPECTED_DOCUMENTS = {
    "geoprocessing.md": 25,
    "geodatabase.md": 32,
    "coordinate_systems.md": 39,
    "topology_and_data_quality.md": 44,
    "spatial_analysis.md": 61,
    "arcpy_automation.md": 60,
    "arcgis_enterprise.md": 63,
}

total_sections = 0
total_words = 0
total_code_blocks = 0
issues = []

print("=" * 65)
print("ARCGIS KNOWLEDGE DOCUMENT VALIDATION")
print("=" * 65)

for filename, expected_sections in EXPECTED_DOCUMENTS.items():

    path = SOURCE_FOLDER / filename

    if not path.exists():
        issues.append(f"Missing file: {filename}")
        continue

    text = path.read_text(encoding="utf-8-sig")

    sections = re.findall(
        r"^##\s+(\d+)\.\s+(.+)$",
        text,
        flags=re.MULTILINE
    )

    section_count = len(sections)
    word_count = len(text.split())

    fences = re.findall(
        r"^\s*```[^\n]*$",
        text,
        flags=re.MULTILINE
    )

    code_blocks = len(fences) // 2

    if len(fences) % 2 != 0:
        issues.append(
            f"{filename}: unclosed code block"
        )

    if section_count != expected_sections:
        issues.append(
            f"{filename}: expected {expected_sections} "
            f"sections, found {section_count}"
        )

    section_numbers = [
        int(number) for number, title in sections
    ]

    if section_numbers != list(
        range(1, expected_sections + 1)
    ):
        issues.append(
            f"{filename}: incorrect section numbering"
        )

    required_metadata = [
        "Document ID:",
        "Source type:",
        "Review status:",
        "Content origin:",
    ]

    for field in required_metadata:
        if field not in text:
            issues.append(
                f"{filename}: missing {field}"
            )

    total_sections += section_count
    total_words += word_count
    total_code_blocks += code_blocks

    print(f"\nDocument: {filename}")
    print(f"  Sections: {section_count}")
    print(f"  Words: {word_count}")
    print(f"  Code blocks: {code_blocks}")

print("\n" + "=" * 65)
print("VALIDATION SUMMARY")
print("=" * 65)

print(f"Expected documents: {len(EXPECTED_DOCUMENTS)}")
print(f"Total sections: {total_sections}")
print(f"Total words: {total_words}")
print(f"Total code blocks: {total_code_blocks}")
print(f"Detected issues: {len(issues)}")

if issues:
    print("\nVALIDATION FAILED")

    for issue in issues:
        print(f"  - {issue}")

    raise SystemExit(1)

else:
    print("\nVALIDATION PASSED")
