import json
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parent

CANDIDATES_PATH = ROOT / "pooled_candidates_v2.local.json"
ANNOTATIONS_PATH = ROOT / "pooled_annotations_v2.local.json"
SPLIT_PATH = ROOT / "dataset_split.json"


st.set_page_config(
    page_title="GeoAssist Evaluation",
    page_icon="🌍",
    layout="wide"
)


def load_data():

    path = (
        ANNOTATIONS_PATH
        if ANNOTATIONS_PATH.exists()
        else CANDIDATES_PATH
    )

    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save_data():

    temporary_path = ANNOTATIONS_PATH.with_suffix(".tmp")

    with open(
        temporary_path, "w", encoding="utf-8"
    ) as file:

        json.dump(
            st.session_state.data,
            file,
            indent=2,
            ensure_ascii=False
        )

    temporary_path.replace(ANNOTATIONS_PATH)


def update_label(candidate, label):

    candidate["relevant"] = label

    save_data()
    st.rerun()


def calculate_progress(items):

    candidates = [
        candidate
        for item in items
        for candidate in item["candidates"]
    ]

    total = len(candidates)

    reviewed = sum(
        c["relevant"] is not None
        for c in candidates
    )

    relevant = sum(
        c["relevant"] is True
        for c in candidates
    )

    irrelevant = sum(
        c["relevant"] is False
        for c in candidates
    )

    return total, reviewed, relevant, irrelevant


if "data" not in st.session_state:
    st.session_state.data = load_data()


with open(SPLIT_PATH, encoding="utf-8") as file:
    dataset_split = json.load(file)


development_ids = {
    item["id"]
    for item in dataset_split["development"]
}

held_out_ids = {
    item["id"]
    for item in dataset_split["held_out"]
}


st.title("🌍 GeoAssist — Retrieval Evaluation")

st.caption(
    "Blinded relevance annotation for semantic "
    "and hybrid retrieval."
)


total, reviewed, relevant, irrelevant = (
    calculate_progress(st.session_state.data)
)


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total passages", total)
col2.metric("Reviewed", reviewed)
col3.metric("Relevant", relevant)
col4.metric("Remaining", total - reviewed)


st.progress(reviewed / total if total else 0)

st.caption(
    f"Overall progress: "
    f"{reviewed / total * 100:.2f}%"
    if total else "No candidates"
)


with st.sidebar:

    st.header("Evaluation subset")

    subset = st.radio(
        "Select subset",
        ["Development", "Held-out"]
    )

    selected_ids = (
        development_ids
        if subset == "Development"
        else held_out_ids
    )

    selected_items = [
        item
        for item in st.session_state.data
        if item["id"] in selected_ids
    ]

    sub_total, sub_reviewed, _, _ = (
        calculate_progress(selected_items)
    )

    st.metric(
        "Subset progress",
        f"{sub_reviewed}/{sub_total}"
    )

    st.progress(
        sub_reviewed / sub_total
        if sub_total else 0
    )

    st.divider()

    only_unreviewed = st.checkbox(
        "Show only unreviewed passages",
        value=True
    )

    st.divider()

    st.subheader("Relevance criteria")

    st.markdown("""
    **Relevant**

    - Directly answers the question.
    - Supports a meaningful part of the answer.
    - Provides a useful method or example.

    **Not relevant**

    - Only matches keywords.
    - Contains unrelated information.
    - Contains exercises without useful answers.
    - Contains superficial mentions.

    Leave uncertain passages unreviewed.
    """)


question_ids = [
    item["id"]
    for item in selected_items
]

questions_by_id = {
    item["id"]: item
    for item in selected_items
}


selected_question_id = st.selectbox(
    "Select a question",
    question_ids,
    format_func=lambda qid: (
        f"{qid} — "
        f"{questions_by_id[qid]['question']}"
    )
)


item = questions_by_id[selected_question_id]


st.header(item["question"])

st.caption(f"Category: {item['category']}")


q_total = len(item["candidates"])

q_reviewed = sum(
    c["relevant"] is not None
    for c in item["candidates"]
)

st.write(
    f"Question progress: {q_reviewed}/{q_total}"
)

st.progress(
    q_reviewed / q_total if q_total else 0
)


if q_reviewed == q_total:
    st.success("All passages reviewed for this question.")


for index, candidate in enumerate(
    item["candidates"], start=1
):

    if (
        only_unreviewed
        and candidate["relevant"] is not None
    ):
        continue

    with st.container(border=True):

        st.subheader(f"Passage {index}")

        st.caption(
            f"{candidate['title']} | "
            f"PDF page {candidate['page_number']}"
        )

        st.write(candidate["text"])

        label = candidate["relevant"]

        if label is True:
            st.success("Relevant")

        elif label is False:
            st.error("Not relevant")

        else:
            st.info("Unreviewed")

        key = f"{item['id']}_{candidate['chunk_id']}"

        col1, col2, col3 = st.columns(3)

        if col1.button(
            "Relevant",
            key=f"{key}_yes"
        ):
            update_label(candidate, True)

        if col2.button(
            "Not relevant",
            key=f"{key}_no"
        ):
            update_label(candidate, False)

        if col3.button(
            "Reset",
            key=f"{key}_reset"
        ):
            update_label(candidate, None)
