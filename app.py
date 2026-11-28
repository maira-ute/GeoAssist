
import streamlit as st
import chromadb

from rag_pipeline import RAGPipeline
from search_knowledge import DATABASE_PATH, COLLECTION_NAME


# Configure the web page
st.set_page_config(
    page_title="GeoAssist",
    page_icon="🌍",
    layout="centered"
)


# Initialize the RAG pipeline
@st.cache_resource
def load_rag():
    return RAGPipeline()


rag = load_rag()


# Get knowledge base statistics from ChromaDB
def get_knowledge_stats():

    client = chromadb.PersistentClient(
        path=DATABASE_PATH
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    total_chunks = collection.count()

    results = collection.get(
        include=["metadatas"]
    )

    books = {
        metadata["title"]
        for metadata in results["metadatas"]
    }

    return total_chunks, sorted(books)


total_chunks, books = get_knowledge_stats()


# Display source references
def display_sources(sources):

    if sources:
        with st.expander("📚 Retrieved sources"):
            for i, source in enumerate(sources, 1):
                st.write(f"[Source {i}] {source}")


# Application title and description
st.title("🌍 GeoAssist")
st.subheader("AI Assistant for GIS Analysts")

st.write(
    "Ask questions about GIS, spatial analysis, "
    "coordinate systems, cartography, and geographic data."
)


# Sidebar with application information
with st.sidebar:

    st.header("About GeoAssist")

    st.write(
        "A local GIS knowledge assistant powered by "
        "Retrieval-Augmented Generation (RAG)."
    )

    st.markdown("""
    **Technology stack**
    - Python
    - Streamlit
    - Ollama
    - Llama 3.2 3B
    - ChromaDB
    - Sentence Transformers
    """)

    st.success("RAG mode enabled")

    st.info("Running locally. No API key required.")

    st.divider()

    # Display dynamic knowledge base statistics
    st.header("Knowledge base")

    st.metric("Indexed textbooks", len(books))

    st.metric("Indexed text chunks", total_chunks)

    with st.expander("View indexed textbooks"):

        for book in books:
            st.write(f"• {book}")

    st.divider()

    # Clear conversation history
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()


# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if "sources" in message:
            display_sources(message["sources"])


# Accept a question from the user
question = st.chat_input("Ask a GIS-related question...")


if question:

    # Save and display the user's question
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

        with st.spinner(
            "Searching GIS knowledge base and generating answer..."
        ):
            result = rag.answer(question)

        answer = result["answer"]
        sources = result["sources"]

        st.markdown(answer)

        display_sources(sources)

    # Save the answer and source references
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources
        }
    )
