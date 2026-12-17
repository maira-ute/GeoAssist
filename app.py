
import time

import streamlit as st
import chromadb

from rag_pipeline import RAGPipeline
from enriched_rag_pipeline import EnrichedRAGPipeline
from search_knowledge import DATABASE_PATH, COLLECTION_NAME


# Knowledge base configuration
KNOWLEDGE_BASES = {
    "Baseline": {
        "label": "Original — GIS textbooks",
        "database_path": DATABASE_PATH,
        "description": "Original textbook-based knowledge base."
    },
    "Enhanced E": {
        "label": "Enhanced E — Expanded GIS knowledge",
        "database_path": "data/chroma_db_enriched",
        "description": (
            "GIS textbooks, QGIS documentation, "
            "and ArcGIS educational notes."
        )
    }
}


# Configure the web page
st.set_page_config(
    page_title="GeoAssist",
    page_icon="🌍",
    layout="centered"
)


# Initialize the selected RAG pipeline
@st.cache_resource
def load_rag(mode):

    if mode == "Enhanced E":
        return EnrichedRAGPipeline()

    return RAGPipeline()


# Get knowledge base statistics
@st.cache_data(ttl=60)
def get_knowledge_stats(database_path):

    client = chromadb.PersistentClient(
        path=database_path
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    total_chunks = collection.count()

    results = collection.get(
        include=["metadatas"]
    )

    groups = {
        "gis_textbooks": {
            "titles": set(),
            "chunks": 0
        },
        "qgis_documentation": {
            "titles": set(),
            "chunks": 0
        },
        "arcgis_educational_notes": {
            "titles": set(),
            "chunks": 0
        }
    }

    for metadata in results["metadatas"]:

        group = metadata.get(
            "source_group",
            "gis_textbooks"
        )

        title = metadata.get(
            "title",
            "Unknown source"
        )

        if group not in groups:
            groups[group] = {
                "titles": set(),
                "chunks": 0
            }

        groups[group]["titles"].add(title)
        groups[group]["chunks"] += 1

    for group in groups.values():
        group["titles"] = sorted(group["titles"])

    return total_chunks, groups


# Display source references
def display_sources(sources):

    if sources:

        with st.expander("📚 Retrieved sources"):

            for i, source in enumerate(sources, 1):

                source_text = str(source)

                if not source_text.startswith("[Source "):
                    source_text = (
                        f"[Source {i}] {source_text}"
                    )

                st.markdown(source_text)
                st.divider()


# Display answer information
def display_answer_info(message):

    mode = message.get("knowledge_base")
    response_time = message.get("response_time")

    details = []

    if mode:
        details.append(
            f"Knowledge base: {mode}"
        )

    if response_time is not None:
        details.append(
            f"Response time: {response_time:.2f} seconds"
        )

    if details:
        st.caption(" | ".join(details))


# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Application title and description
st.title("🌍 GeoAssist")

st.subheader("AI Assistant for GIS Analysts")

st.write(
    "Ask questions about GIS, spatial analysis, "
    "coordinate systems, cartography, geographic data, "
    "QGIS, ArcGIS Pro, ArcPy, and ArcGIS Enterprise."
)


# Sidebar
with st.sidebar:

    st.header("About GeoAssist")

    st.write(
        "A local GIS knowledge assistant powered by "
        "Retrieval-Augmented Generation (RAG)."
    )

    st.success("RAG mode enabled")

    st.info(
        "Local answer generation. "
        "No API key required."
    )

    st.divider()

    # Knowledge base selector
    st.header("Knowledge base")

    selected_mode = st.radio(
        "Select knowledge base",
        options=list(KNOWLEDGE_BASES.keys()),
        index=1,
        format_func=lambda mode: (
            KNOWLEDGE_BASES[mode]["label"]
        )
    )

    configuration = KNOWLEDGE_BASES[selected_mode]

    st.caption(configuration["description"])

    # Load statistics
    try:

        total_chunks, groups = get_knowledge_stats(
            configuration["database_path"]
        )

    except Exception as error:

        st.error(
            "Unable to load the selected knowledge base."
        )

        st.caption(str(error))

        st.stop()

    # Overall knowledge base statistics
    st.metric(
        "Indexed text chunks",
        f"{total_chunks:,}"
    )

    # Textbook statistics
    textbooks = groups["gis_textbooks"]

    st.metric(
        "Indexed textbooks",
        len(textbooks["titles"])
    )

    with st.expander("📚 GIS textbooks"):

        st.caption(
            f"{textbooks['chunks']:,} indexed chunks"
        )

        for title in textbooks["titles"]:
            st.write(f"• {title}")

    # Enhanced knowledge base statistics
    if selected_mode == "Enhanced E":

        qgis_docs = groups["qgis_documentation"]

        arcgis_notes = groups[
            "arcgis_educational_notes"
        ]

        st.metric(
            "QGIS documentation files",
            len(qgis_docs["titles"])
        )

        with st.expander("📖 QGIS documentation"):

            st.caption(
                f"{qgis_docs['chunks']:,} indexed chunks"
            )

            for title in qgis_docs["titles"]:
                st.write(f"• {title}")

        st.metric(
            "ArcGIS educational documents",
            len(arcgis_notes["titles"])
        )

        with st.expander("📝 ArcGIS educational notes"):

            st.caption(
                f"{arcgis_notes['chunks']:,} indexed chunks"
            )

            for title in arcgis_notes["titles"]:
                st.write(f"• {title}")

        st.warning(
            "ArcGIS educational notes are AI-assisted "
            "and have not been technically verified. "
            "They are not official Esri documentation."
        )

    st.divider()

    # Technology stack
    with st.expander("Technology stack"):

        st.markdown("""
        - Python
        - Streamlit
        - Ollama
        - Llama 3.2 3B
        - ChromaDB
        - Sentence Transformers
        - all-MiniLM-L6-v2 embeddings
        - Semantic retrieval
        """)

    st.divider()

    # Clear conversation history
    if st.button(
        "Clear conversation",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()


# Load selected pipeline
rag = load_rag(selected_mode)


# Display active configuration
st.caption(
    f"Active knowledge base: {selected_mode} "
    f"· {total_chunks:,} indexed chunks"
)


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_answer_info(message)

            if "sources" in message:
                display_sources(message["sources"])


# Accept a question
question = st.chat_input(
    "Ask a GIS-related question..."
)


if question:

    # Save the user's question
    st.session_state.messages.append(
        {
            "role": "user",
            "content": question
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    # Retrieve knowledge and generate an answer
    with st.chat_message("assistant"):

        try:

            start = time.perf_counter()

            with st.spinner(
                f"Searching {selected_mode} knowledge "
                "base and generating answer..."
            ):

                result = rag.answer(
                    question,
                    top_k=3
                )

            response_time = (
                time.perf_counter() - start
            )

            answer = result["answer"]
            sources = result["sources"]

            assistant_message = {
                "role": "assistant",
                "content": answer,
                "sources": sources,
                "knowledge_base": selected_mode,
                "response_time": response_time
            }

            st.markdown(answer)

            display_answer_info(assistant_message)

            display_sources(sources)

            # Save the generated answer
            st.session_state.messages.append(
                assistant_message
            )

        except Exception as error:

            st.error(
                "GeoAssist was unable to generate "
                "an answer."
            )

            st.caption(
                "Check that Ollama is running and "
                "the selected knowledge base is available."
            )

            with st.expander("Technical error details"):
                st.code(str(error))
