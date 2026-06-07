from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import ollama

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

chunks = []
index = None

def load_pdf(pdf_path):

    global chunks
    global index

    reader = PdfReader(pdf_path)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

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

    embeddings = embedding_model.encode(
        chunks,
        convert_to_numpy=True
    )

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(
        dimension
    )

    index.add(embeddings)

def ask_question(question):

    global chunks
    global index

    query_embedding = embedding_model.encode(
        [question],
        convert_to_numpy=True
    )

    distances, indices = index.search(
        query_embedding,
        5
    )

    context = ""

    for idx in indices[0]:
        context += chunks[idx] + "\n\n"

    prompt = f"""
Use only the context.

Context:
{context}

Question:
{question}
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

    return response["message"]["content"]