import numpy as np

import rag_engine

from rag_engine import (
    split_text,
    build_index,
    retrieve_context
)

def test_split_short_text():

    text = "DNA stores genetic information."

    chunks = split_text(text)

    assert len(chunks) == 1

    assert chunks[0] == text

def test_split_long_text():

    text = (
        "Mitochondria produce ATP through "
        "cellular respiration.\n"
    ) * 1000

    chunks = split_text(text)

    assert len(chunks) > 1

    assert all(
        isinstance(chunk, str)
        for chunk in chunks
    )

    assert all(
        chunk.strip()
        for chunk in chunks
    )

def test_build_index(monkeypatch):

    def mock_embed_texts(texts, *args, **kwargs):

        return np.array([
            [1.0, 0.0, 0.0]
            for text in texts
        ])

    monkeypatch.setattr(
        rag_engine,
        "embed_texts",
        mock_embed_texts
    )

    text = "DNA contains genetic information."

    chunks, embeddings = build_index(text)

    assert len(chunks) == 1

    assert len(embeddings) == len(chunks)

    assert embeddings.shape == (1, 3)

def test_retrieve_context(monkeypatch):

    chunks = [
        "DNA stores genetic information.",
        "Python is a programming language.",
        "ATP provides energy for cells."
    ]

    embeddings = np.array([
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0]
    ])

    def mock_embed_texts(texts, *args, **kwargs):

        return np.array([
            [1.0, 0.0, 0.0]
        ])

    monkeypatch.setattr(
        rag_engine,
        "embed_texts",
        mock_embed_texts
    )

    context = retrieve_context(
        "What is DNA?",
        chunks,
        embeddings,
        top_k=1
    )

    assert chunks[0] in context

    assert chunks[1] not in context

    assert chunks[2] not in context