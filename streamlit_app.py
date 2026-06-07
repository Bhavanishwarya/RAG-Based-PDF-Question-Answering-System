import streamlit as st
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import ollama

st.title("📄 RAG PDF Assistant")

uploaded_file = st.file_uploader(
    "Upload PDF",
    type="pdf"
)

if uploaded_file:

    # Read PDF
    reader = PdfReader(uploaded_file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    # Remove references section if present
    if "REFERENCES" in text.upper():
        text = text[:text.upper().find("REFERENCES")]

    # Chunking
    chunk_size = 1000
    chunk_overlap = 200

    chunks = []

    for i in range(
        0,
        len(text),
        chunk_size - chunk_overlap
    ):
        chunks.append(
            text[i:i + chunk_size]
        )

    # Embeddings
    embedding_model = SentenceTransformer(
        "all-MiniLM-L6-v2"
    )

    embeddings = embedding_model.encode(
        chunks,
        convert_to_numpy=True
    )

    # FAISS
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(
        dimension
    )

    index.add(embeddings)

    st.success(
        f"Document processed! {len(chunks)} chunks created."
    )

    query = st.text_input(
        "Ask a question"
    )

    if query:

        query_embedding = embedding_model.encode(
            [query],
            convert_to_numpy=True
        )

        distances, indices = index.search(
            query_embedding,
            5
        )

        context = ""

        for idx in indices[0]:
            context += chunks[idx]
            context += "\n\n"

        prompt = f"""
You are answering questions about a PDF document.

Use only the context provided.

Context:
{context}

Question:
{query}
"""

        response = ollama.chat(
            model="llama3.2",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        st.subheader("Answer")

        st.write(
            response["message"]["content"]
        )

        with st.expander(
            "Retrieved Context"
        ):
            st.write(context)