import numpy as np

from google.genai import types
from ai_service import client

EMBEDDING_MODEL = "gemini-embedding-001"

def split_text(
        text,
        chunk_size=1000,
        overlap=200
):
    if not 0 <= overlap < chunk_size:
        raise ValueError("Invalid overlap.")

    chunks = []
    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start += chunk_size - overlap

    return chunks

def embed_texts(texts, task_type):

    vectors = []

    batch_size = 16

    for start in range(0, len(texts), batch_size):

        batch = texts[start:start + batch_size]

        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type
            )
        )

        if not response.embeddings:
            raise ValueError("No embeddings returns.")

        for embedding in response.embeddings:

            if not embedding.values:
                raise ValueError("Empty embedding.")

            vectors.append(embedding.values)

    if len(vectors) != len(texts):
        raise ValueError("Incorrect embedding count.")

    return np.array(vectors, dtype=np.float32)

def build_index(document_text):

    chunks = split_text(document_text)

    if not chunks:
        raise ValueError("No text chunks found.")

    embeddings = embed_texts(
        chunks,
        task_type="RETRIEVAL_DOCUMENT"
    )

    return chunks, embeddings

def retrieve_context(
        question, 
        chunks,
        embeddings,
        top_k=4
):

    question_vector = embed_texts(
        [question],
        task_type="RETRIEVAL_QUERY"
    )[0]

    dot_products = embeddings @ question_vector

    document_norms = np.linalg.norm(
        embeddings,
        axis=1
    )

    question_norm = np.linalg.norm(
        question_vector
    )

    similarities = dot_products / np.maximum(
        document_norms * question_norm,
        1e-10
    )

    top_indices = np.argsort(
        similarities
    )[::-1][:top_k]

    context = "\n\n".join(
        chunks[i] for i in top_indices
    )

    return context