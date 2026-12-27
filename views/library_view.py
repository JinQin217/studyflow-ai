import streamlit as st

from database import list_documents
from ui import render_document_library


def render_library():

    render_document_library(
        list_documents()
    )

    st.divider()


def render_selected_document(document_text):

    st.subheader("Selected Document")

    st.text_area(
        "Extracted Text",
        value=document_text,
        height=300,
        disabled=True
    )

    st.metric(
        "Character Count",
        len(document_text)
    )