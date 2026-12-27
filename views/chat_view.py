import streamlit as st

from ai_service import ask_document

from rag_engine import (
    build_index,
    retrieve_context
)

from error_handler import get_error_message


def render_chat(
    document_text,
    document_id,
    search_mode,
    top_k
):
    st.header("AI Tutor")

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])
 
    question = st.chat_input(
        "Ask a question about your document..."
    )

    if question and question.strip():

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            try:
            
                with st.spinner("AI is thinking..."):

                    if search_mode == "RAG Mode":

                        if (
                            st.session_state.rag_document_id
                            != document_id
                        ):

                            chunks, embeddings = build_index(
                                document_text
                            )

                            st.session_state.rag_chunks = chunks
                            st.session_state.rag_embeddings = embeddings

                            st.session_state.rag_document_id = document_id

                        context = retrieve_context(
                            question,
                            st.session_state.rag_chunks,
                            st.session_state.rag_embeddings,
                            top_k=top_k
                        )

                    else:

                        context = document_text

                    answer = ask_document(
                        context,
                        question,
                        st.session_state.messages
                    )
            
                st.markdown(answer)

                original_length = len(document_text)
                context_length = len(context)

                st.caption(
                    f"Mode: {search_mode} | "
                    f"Context: {context_length:,} / "
                    f"{original_length:,} characters"
                )

                if search_mode == "RAG Mode":

                    with st.expander("view Retrieved Context"):

                        st.text(context)

                st.session_state.messages.append({
                    "role": "user", 
                    "content": question
                })

                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": answer
                })

            except Exception as error:
                st.error(get_error_message(error))