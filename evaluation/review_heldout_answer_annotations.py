import copy
import json
import re
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
EVALUATION_DIR = ROOT / "evaluation"




def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save_json(data, path):
    temporary_path = path.with_suffix(".tmp")

    with open(
        temporary_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_path.replace(path)


st.set_page_config(
    page_title="GeoAssist Annotation Review",
    page_icon="🌍",
    layout="wide"
)


st.title("GeoAssist — Answer Quality Review")

pipeline = st.sidebar.selectbox(
    "Pipeline", ["baseline", "enhanced_d"], index=0
)
ANNOTATIONS_PATH = EVALUATION_DIR / f"{pipeline}_answer_annotations_batch_heldout.json"
ANSWERS_PATH = EVALUATION_DIR / f"{pipeline}_answers_heldout.local.json"
REVIEWED_PATH = EVALUATION_DIR / f"{pipeline}_answer_annotations_reviewed_heldout.json"
state_key = f"review_data_{pipeline}"
st.caption(f"Held-out researcher verification of AI-assisted annotations: {pipeline}")

original_annotations = load_json(ANNOTATIONS_PATH)
answers = load_json(ANSWERS_PATH)
context = load_json(EVALUATION_DIR / ("answer_quality_context_heldout.local.json" if pipeline == "baseline" else "retrieval_depth_heldout.local.json"))


answer_map = {
    (item["id"], item["run"]): item
    for item in answers["results"]
}

context_map = {
    item["id"]: item
    for item in context["results"]
}


annotation_keys = [(item["id"], item["run"]) for item in original_annotations["results"]]
if (not answers.get("completed") or len(annotation_keys) != 36
        or len(set(annotation_keys)) != 36 or set(annotation_keys) != set(answer_map)
        or len(answers["results"]) != 36
        or any(qid not in context_map for qid, _ in annotation_keys)
        or original_annotations.get("pipeline") != pipeline
        or answers.get("pipeline") != pipeline):
    st.error("Input files are incomplete or do not match the selected pipeline.")
    st.stop()

if state_key not in st.session_state:

    if REVIEWED_PATH.exists():
        st.session_state[state_key] = load_json(
            REVIEWED_PATH
        )

    else:
        data = copy.deepcopy(original_annotations)

        data["researcher_verified"] = False

        data["annotation_method"] = (
            "AI-assisted annotation with researcher review"
        )

        for record in data["results"]:
            record["reviewed"] = False
            record["review_notes"] = ""

        st.session_state[state_key] = data


review_data = st.session_state[state_key]

records = review_data["results"]
if (len(records) != 36 or {(r["id"], r["run"]) for r in records} != set(annotation_keys)
        or review_data.get("pipeline") != pipeline):
    st.error("Saved review does not match the selected pipeline.")
    st.stop()

records.sort(
    key=lambda item: (item["id"], item["run"])
)

total = len(records)

reviewed_count = sum(
    record.get("reviewed", False)
    for record in records
)


st.sidebar.header("Review progress")

st.sidebar.metric(
    "Reviewed answers",
    f"{reviewed_count}/{total}"
)

st.sidebar.progress(reviewed_count / total)

st.sidebar.caption(
    f"Completion: {reviewed_count / total * 100:.1f}%"
)


labels = [
    f"{record['id']} — Run {record['run']} "
    f"{'✓' if record.get('reviewed', False) else '○'}"
    for record in records
]


selected_index = st.sidebar.selectbox(
    "Select answer",
    options=list(range(total)),
    format_func=lambda index: labels[index],
    key=f"selected_answer_{pipeline}"
)


record = records[selected_index]

question_id = record["id"]
run = record["run"]

answer = answer_map[(question_id, run)]
question = context_map[question_id]

prefix = f"{pipeline}_{question_id}_{run}"


st.header(f"{question_id} — Run {run}")

st.caption(
    f"Category: {question['category']}"
)

st.subheader("Question")
st.write(question["question"])


left, right = st.columns([1, 1])


with left:

    st.subheader("Generated answer")

    st.info(answer["answer"])

    st.caption(
        f"Words: {answer['word_count']} | "
        f"Generation time: "
        f"{answer['generation_latency_seconds']:.2f} s"
    )


with right:

    st.subheader("Retrieved evidence")

    for source in question["sources"]:

        number = source["source_number"]
        metadata = source["metadata"]

        title = metadata["title"]
        page = metadata["page_number"]

        with st.expander(
            f"Source {number} — {title}, page {page}",
            expanded=True
        ):

            st.write(source["text"])

            st.caption(
                f"Chunk ID: {source['chunk_id']}"
            )


st.divider()

st.subheader("1. Answer completeness")

st.caption(
    "Mark an element as covered only when the answer "
    "correctly communicates its essential meaning. "
    "Partial or contradictory explanations receive zero."
)


updated_elements = []

for index, element in enumerate(
    question["expected_elements"]
):

    covered = st.checkbox(
        f"Element {index + 1}: {element}",
        value=record["expected_elements_covered"][index],
        key=f"{prefix}_element_{index}"
    )

    updated_elements.append(covered)


st.metric(
    "Answer completeness",
    f"{sum(updated_elements)}/{len(updated_elements)}"
)


st.divider()

st.subheader("2. Factual claims and citations")

st.caption(
    "Check whether each claim is supported by the "
    "retrieved evidence and whether its cited sources "
    "actually support that claim."
)


valid_sources = [
    source["source_number"]
    for source in question["sources"]
]

# Recognize explicit individual and grouped source references.
explicit_sources = set()
for match in re.finditer(r"\[\s*Sources?\s+([^\]]+)\]", answer["answer"], re.I):
    explicit_sources.update(int(n) for n in re.findall(r"\d+", match.group(1)))
st.caption(f"Explicit citation candidates detected: {sorted(explicit_sources)}. Check the original answer manually; detection is only a hint.")
updated_claims = []


for index, claim in enumerate(record["claims"]):

    claim_prefix = f"{prefix}_claim_{index}"

    with st.container(border=True):

        st.markdown(f"**Claim {index + 1}**")

        claim_text = st.text_area(
            "Claim description",
            value=claim["claim"],
            key=f"{claim_prefix}_text"
        )

        remove_claim = st.checkbox(
            "Remove this claim from evaluation",
            value=False,
            key=f"{claim_prefix}_remove"
        )

        supported = st.checkbox(
            "Supported by retrieved evidence",
            value=claim["supported"],
            key=f"{claim_prefix}_supported"
        )

        citation_options = sorted(
            set(valid_sources)
            | set(claim["cited_sources"])
        )

        cited_sources = st.multiselect(
            "Sources actually cited for this claim",
            options=citation_options,
            default=claim["cited_sources"],
            format_func=lambda number: f"Source {number}",
            key=f"{claim_prefix}_cited"
        )

        eligible_sources = [
            number
            for number in cited_sources
            if number in valid_sources
        ]

        default_supported = [
            number
            for number in claim["supported_cited_sources"]
            if number in eligible_sources
        ]

        supported_sources = st.multiselect(
            "Cited sources that genuinely support the claim",
            options=eligible_sources,
            default=default_supported,
            format_func=lambda number: f"Source {number}",
            key=f"{claim_prefix}_supported_sources"
        )

        if not supported:
            supported_sources = []
        supported_sources = [n for n in supported_sources if n in cited_sources and n in valid_sources]

        if not remove_claim:

            updated_claims.append({
                "claim": claim_text.strip(),
                "supported": supported,
                "cited_sources": cited_sources,
                "supported_cited_sources":
                    supported_sources
            })


with st.expander("Add a missing factual claim"):

    new_claim_text = st.text_area(
        "Missing claim",
        key=f"{prefix}_new_claim"
    )

    new_supported = st.checkbox(
        "Missing claim is supported by evidence",
        key=f"{prefix}_new_supported"
    )

    new_cited = st.multiselect(
        "Sources cited for missing claim",
        options=valid_sources,
        key=f"{prefix}_new_cited"
    )

    new_supported_sources = st.multiselect(
        "Supporting cited sources",
        options=new_cited,
        key=f"{prefix}_new_supported_sources"
    )

    if new_claim_text.strip():

        updated_claims.append({
            "claim": new_claim_text.strip(),
            "supported": new_supported,
            "cited_sources": new_cited,
            "supported_cited_sources": (
                [n for n in new_supported_sources if n in new_cited]
                if new_supported else []
            )
        })


st.divider()

st.subheader("3. Review decision")

notes = st.text_area(
    "Review notes (optional)",
    value=record.get("review_notes", ""),
    key=f"{prefix}_notes"
)

confirmed = st.checkbox(
    "I have reviewed the answer, expected elements, "
    "factual claims and source citations.",
    value=record.get("reviewed", False),
    key=f"{prefix}_confirmed"
)


if st.button(
    "Save review",
    type="primary",
    use_container_width=True
):

    if any(
        not claim["claim"]
        for claim in updated_claims
    ):

        st.error("Claim descriptions cannot be empty.")

    elif any(n not in valid_sources for c in updated_claims for n in c["cited_sources"]):
        st.error("Invalid source number: note it and stop for evaluator adjustment; do not silently discard it.")
    else:

        record["expected_elements_covered"] = (
            updated_elements
        )

        record["claims"] = updated_claims
        record["review_notes"] = notes
        record["reviewed"] = confirmed

        review_data["researcher_verified"] = all(
            item.get("reviewed", False)
            for item in records
        )

        save_json(review_data, REVIEWED_PATH)

        # Reset claim widgets after editing the claim list.
        for key in list(st.session_state.keys()):
            if key.startswith(f"{prefix}_"):

                del st.session_state[key]

        st.rerun()


if record.get("reviewed", False):
    st.success("This answer has been reviewed and saved.")


if review_data["researcher_verified"]:

    st.success(
        "All answers have been reviewed. "
        "Researcher verification is complete."
    )


st.sidebar.divider()

st.sidebar.caption("Reviewed annotations are saved to:")

st.sidebar.code(
    REVIEWED_PATH.name,
    language=None
)

st.sidebar.caption(
    "The original AI-assisted annotations remain unchanged."
)