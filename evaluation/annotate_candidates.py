import json
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parent

CANDIDATES_PATH = ROOT / "candidates.local.json"
ANNOTATIONS_PATH = ROOT / "annotations.local.json"


st.set_page_config(
    page_title="GeoAssist - Evaluation",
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

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(
            st.session_state.data,
            file,
            indent=2,
            ensure_ascii=False
        )

    temporary_path.replace(ANNOTATIONS_PATH)


if "data" not in st.session_state:
    st.session_state.data = load_data()


data = st.session_state.data

total = sum(
    len(item["candidates"])
    for item in data
)

reviewed = sum(
    candidate["relevant"] is not None
    for item in data
    for candidate in item["candidates"]
)

relevant = sum(
    candidate["relevant"] is True
    for item in data
    for candidate in item["candidates"]
)


st.title("🌍 GeoAssist — Relevance Annotation")

st.write(
    "Evaluate whether each textbook passage "
    "provides useful information for answering "
    "the corresponding GIS question."
)

col1, col2, col3 = st.columns(3)

col1.metric("Total passages", total)
col2.metric("Reviewed", reviewed)
col3.metric("Relevant passages", relevant)

st.progress(reviewed / total if total else 0)

st.caption(f"Progress: {reviewed} / {total} passages")


with st.sidebar:

    st.header("Annotation guidelines")

    st.markdown("""
    **Relevant**

    The passage contains information that directly
    answers the question or supports a meaningful
    part of the answer.

    **Not relevant**

    The passage discusses an unrelated topic,
    only mentions the terminology, or does not
    provide useful information for the answer.

    **Unreviewed**

    Leave the passage unreviewed if you are unsure.
    Return to it later.

    Evaluate the content, not the textbook title
    or the presence of matching keywords.
    """)


question_index = st.selectbox(
    "Select a question",
    options=list(range(len(data))),
    format_func=lambda i: (
        f"{data[i]['id']} — {data[i]['question']}"
    )
)

item = data[question_index]

st.divider()

st.subheader(item["question"])

st.caption(f"Category: {item['category']}")

question_reviewed = sum(
    candidate["relevant"] is not None
    for candidate in item["candidates"]
)

st.write(
    f"Reviewed for this question: "
    f"{question_reviewed} / {len(item['candidates'])}"
)


show_unreviewed = st.checkbox(
    "Show only unreviewed passages",
    value=False
)


def annotate(q_index, c_index, value):
    st.session_state.data[q_index]["candidates"][
        c_index
    ]["relevant"] = value

    save_data()


for candidate_index, candidate in enumerate(
    item["candidates"]
):

    if (
        show_unreviewed
        and candidate["relevant"] is not None
    ):
        continue

    with st.container(border=True):

        st.markdown(
            f"**Passage {candidate_index + 1}**"
        )

        st.caption(
            f"{candidate['title']} | "
            f"PDF page {candidate['page_number']}"
        )

        st.write(candidate["text"])

        status = candidate["relevant"]

        if status is True:
            st.success("Relevant")

        elif status is False:
            st.error("Not relevant")

        else:
            st.info("Not reviewed")

        col1, col2, col3 = st.columns(3)

        col1.button(
            "Relevant",
            key=f"yes_{question_index}_{candidate_index}",
            on_click=annotate,
            args=(question_index, candidate_index, True)
        )

        col2.button(
            "Not relevant",
            key=f"no_{question_index}_{candidate_index}",
            on_click=annotate,
            args=(question_index, candidate_index, False)
        )

        col3.button(
            "Reset",
            key=f"reset_{question_index}_{candidate_index}",
            on_click=annotate,
            args=(question_index, candidate_index, None)
        )


if reviewed == total and total > 0:
    st.success("All candidate passages have been reviewed!")
