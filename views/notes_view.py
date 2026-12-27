import streamlit as st

from ai_service import generate_study_notes
from error_handler import get_error_message


def render_notes(document_text):
    
    st.header("Study Notes Generator")

    col1, col2 = st.columns(2)

    with col1:
        language = st.selectbox(
            "Language",
            ["English", "Chinese", "Chinese & English"]
        )

    with col2:
        detail_level = st.selectbox(
            "Detail Level",
            ["Brief", "Standard", "Detailed"]
        )

    if st.button("Generate Study Notes"):

        try:
            with st.spinner("Generating study notes..."):

                notes = generate_study_notes(
                    document_text,
                    language,
                    detail_level
                )

                st.session_state.study_notes = notes

        except Exception as error:
            st.error(get_error_message(error))

    if st.session_state.study_notes:

        st.markdown(st.session_state.study_notes)

        st.download_button(
            label="Download Notes",
            data=st.session_state.study_notes,
            file_name="study_notes.md",
            mime="text/markdown"
        )