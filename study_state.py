import streamlit as st

from database import (
    save_study_state,
    load_study_state
)


def initialize_session_state():

    defaults = {
        "messages": [],
        "document_id": None,
        "document_text": "",
        "study_notes": "",
        "quiz": [],
        "quiz_answers": None,
        "quiz_version": 0,
        "flashcards": [],
        "flashcard_index": 0,
        "flashcard_flipped": False,
        "mastered_cards": set(),
        "review_records": {},
        "daily_review_document_id": None,
        "rag_chunks": [],
        "rag_embeddings": None,
        "rag_document_id": None
    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value

def save_current_study_state():

    if st.session_state.document_id is None:

        return

    state = {
        "messages": st.session_state.messages,
        "study_notes": st.session_state.study_notes,
        "quiz": st.session_state.quiz,
        "quiz_answers": st.session_state.quiz_answers,
        "flashcards": st.session_state.flashcards,
        "flashcard_index": st.session_state.flashcard_index,
        "flashcard_flipped": st.session_state.flashcard_flipped,
        "mastered_cards": list(
            st.session_state.mastered_cards
        ),
        "review_records": st.session_state.review_records
    }

    save_study_state(
        st.session_state.document_id,
        state
    )

def restore_study_state(document_id):

    state = load_study_state(document_id) or {}

    defaults = {
        "messages": [],
        "study_notes": "",
        "quiz": [],
        "quiz_answers": None,
        "flashcards": [],
        "flashcard_index": 0,
        "flashcard_flipped": False,
        "review_records": {}
    }

    for key, default in defaults.items():

        st.session_state[key] = state.get(
            key,
            default
        )

    st.session_state.mastered_cards = set(
        state.get("mastered_cards", [])
    )

    st.session_state.daily_review_document_id = None

    st.session_state.quiz_version += 1