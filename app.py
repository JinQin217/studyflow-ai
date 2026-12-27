import hashlib
import streamlit as st

from document_processor import extract_text
from database import (
    init_db,
    save_document,
    list_documents,
    get_document,
)
from ui import (
    apply_styles, 
    render_navigation,
)
from error_handler import get_error_message
from file_validator import (
    validate_file, 
    FileValidationError
)
from study_state import (
    initialize_session_state,
    save_current_study_state,
    restore_study_state
)
from views.dashboard_view import render_dashboard
from views.notes_view import render_notes
from views.quiz_view import render_quiz
from views.flashcards_view import render_flashcards
from views.chat_view import render_chat
from views.library_view import (render_library, render_selected_document)

st.set_page_config(
    page_title="StudyFlow AI",
    page_icon="📚",
    layout="wide"
)

apply_styles()

init_db()

initialize_session_state()

page = render_navigation()

if page == "Learning Dashboard":

    render_dashboard()

    st.stop()   

if page == "Study Assistant":

    render_library()

with st.sidebar:

    st.header("Study Materials")

    document_source = st.radio(
        "Document Source",
        [
            "Upload New Document",
            "Open Saved Document"
        ],
        key="document_source"
    )

    uploaded_file = None
    selected_document = None

    if document_source == "Upload New Document":

        uploaded_file = st.file_uploader(
            "Upload a document",
            type=["pdf", "pptx", "txt"]
        )

    else:

        documents = list_documents()

        if documents:

            document_options = {
                doc[0]: doc[1]
                for doc in documents
            }

            selected_document = st.selectbox(
                "Saved Documents",
                options=list(document_options.keys()),
                format_func=lambda x: (
                    f"{document_options[x]} ({x[:8]})"
                ),
                index=None,
                placeholder="Select a document",
                key="saved_document_id"
            )

        else:

            st.info("No saved documents yet.")

    if page == "AI Tutor":

        st.divider()

        st.subheader("AI Settings")

        search_mode = st.radio(
            "Question Answering Mode",
            ["RAG Mode", "Full Document Mode"]
        )

        top_k = st.slider(
            "Retrieved Chunks",
            min_value=1,
            max_value=10,
            value=4,
            disabled=search_mode != "RAG Mode"
        )

if document_source == "Upload New Document":

    if uploaded_file is None:

        st.session_state.document_id = None
        st.session_state.document_text = ""

        st.info("Upload a document to start studying.")
        st.stop()

    try:

        validate_file(uploaded_file)

    except FileValidationError as error:

        st.error(str(error))
        st.stop()
    
    document_id = hashlib.sha256(
        uploaded_file.getvalue()
    ).hexdigest()

    filename = uploaded_file.name

else:

    if selected_document is None:

        st.session_state.document_id = None
        st.session_state.document_text = ""

        st.info("Select a saved document.")
        st.stop()

    document_id = selected_document
    filename = document_options[document_id]

if document_id != st.session_state.document_id:

    try:

        if document_source == "Upload New Document":

            document_text = extract_text(
                uploaded_file
            )

            if not document_text.strip():

                st.warning(
                    "No readable text was found."
                    "Scanned documents may require OCR."
                )

                st.stop()

            save_document(
                document_id,
                filename,
                document_text
            )

        else:

            saved_document = get_document(
                document_id
            )

            if saved_document is None:
                raise ValueError("Document not found.")

            document_text = saved_document["content"]

        restore_study_state(document_id)

        st.session_state.document_id = document_id
        st.session_state.document_text = document_text

        st.session_state.rag_chunks = []
        st.session_state.rag_embeddings = None
        st.session_state.rag_document_id = None

    except Exception as error:

        st.error(
            get_error_message(error, context="document")
        )
        st.stop()

document_text = st.session_state.document_text

st.success(f"Loaded: {filename}")

if not document_text.strip():

    st.warning("No readable text was found.")
    st.stop()

with st.sidebar:

    if page == "AI Tutor" and st.button("Clear Chat"):

        st.session_state.messages = []

        save_current_study_state()

        st.rerun()

if page == "Study Assistant":

    render_selected_document(document_text)

if page == "Study Notes":

    render_notes(document_text)

if page == "Quiz":

    render_quiz(document_text, document_id)

if page == "Flashcards":

    render_flashcards(document_text, document_id)

if page != "AI Tutor":

    save_current_study_state()
    st.stop()

render_chat(
    document_text,
    document_id,
    search_mode,
    top_k
)

save_current_study_state()