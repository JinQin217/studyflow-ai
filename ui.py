import streamlit as st
from database import (
    delete_document,
    load_quiz_history
)
from dashboard import get_document_statistics

def apply_styles():

    st.markdown("""
        <style>

        .block-container {
            max-width: 1500px;
            padding-top: 3rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3 {
            letter-spacing: -0.025em;
        }

        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 20px;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        }

        div[data-testid="stMetricValue"] {
            color: #172033;
            font-weight: 700;
        }

        div[data-testid="stMetricLabel"] {
            color: #64748B;
        }

        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            min-height: 42px;
            transition: all 0.2s ease;
        }

        .stButton > button:hover {
            border-color: #4F46E5;
            color: #4F46E5;
        }

        .stButton > button[kind="primary"] {
            background-color: #4F46E5;
            color: #FFFFFF;
            border: 1px solid #4F46E5;
            box-shadow: 0 2px 6px rgba(79, 70, 229, 0.20);
        }

        .stButton > button[kind="primary"]:hover {
            background-color: #4338CA;
            color: #FFFFFF;
            border-color: #4338CA;
        }

        .stButton > button[kind="secondary"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
        }

        .stButton > button[kind="secondary"]:hover {
            background-color: #EEF2FF;
            color: #4F46E5;
            border-color: #A5B4FC;
        }

        div[data-testid="stExpander"] {
            background-color: #FFFFFF;
            border-radius: 12px;
        }

        section[data-testid="stSidebar"] {
            border-right: 1px solid #E2E8F0;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 8px 0;
            font-size: 27px;
            font-weight: 750;
            color: #172033;
        }

        .brand-icon {
            background: linear-gradient(
                135deg, #4F46E5, #818CF8
            );
            color: white;
            border-radius: 12px;
            width: 42px;
            height: 42px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 19px;
        }

        </style>
    """, unsafe_allow_html=True)

def render_navigation():

    if "active_page" not in st.session_state:

        st.session_state.active_page = "Learning Dashboard"

    st.markdown("""
        <div class="brand">
            <div class="brand-icon">SF</div>
            <div>
                StudyFlow
                <span style="color:#4F46E5;">AI</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    pages = {
        "Dashboard": "Learning Dashboard",
        "Library": "Study Assistant",
        "AI Tutor": "AI Tutor",
        "Study Notes": "Study Notes",
        "Quiz": "Quiz",
        "Flashcards": "Flashcards"
    }

    columns = st.columns([1.3, 1, 1.1, 1.3, 0.8, 1.2])

    for column, (label, target) in zip(
        columns,
        pages.items()
    ):

        with column:

            is_active = (
                st.session_state.active_page == target
            )

            st.button(
                label,
                key=f"nav_{target}",
                type="primary" if is_active else "secondary",
                on_click=open_page,
                args=(target,),
                use_container_width=True
            )

    st.divider()

    page = st.session_state.active_page

    if page != "Learning Dashboard":

        st.button(
            "← Back to Dashboard",
            key="back_to_dashboard",
            on_click=open_page,
            args=("Learning Dashboard",)
        )

    return page

def open_page(page):

    st.session_state.active_page = page

def render_feature_card(
    title,
    description,
    color,
    background,
    target_page
):

    with st.container(border=True):

        st.markdown(
            f"""
            <div style="
                background: {background};
                padding: 22px;
                border-radius: 10px;
                min-height: 110px;
            ">
                <h3 style="
                    color: {color};
                    margin: 0 0 8px 0;
                ">
                    {title}
                </h3>
                <p style="
                    color: #475569;
                    margin: 0;
                ">
                    {description}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.button(
            f"Open {title}",
            key=f"open_{target_page}",
            on_click=open_page,
            args=(target_page,)
        )

def render_study_tools(history):

    tools_col, activity_col = st.columns([2, 1])

    with tools_col:

        st.subheader("Study Tools")

        col1, col2 = st.columns(2)

        with col1:

            render_feature_card(
                "AI Tutor",
                "Ask questions about your study materials.",
                "#4338CA",
                "#EEF2FF",
                "AI Tutor"
            )

            render_feature_card(
                "Study Notes",
                "Generate structured revision notes.",
                "#047857",
                "#ECFDF5",
                "Study Notes"
            )

        with col2:

            render_feature_card(
                "Quiz",
                "Test your knowledge with AI quizzes.",
                "#7C3AED",
                "#F5F3FF",
                "Quiz"
            )

            render_feature_card(
                "Flashcards",
                "Review using spaced repetition.",
                "#B45309",
                "#FFFBEB",
                "Flashcards"
            )

    with activity_col:

        st.subheader("Recent Activity")

        if not history:

            st.info("No recent quiz activity.")

        for record in history[:4]:

            filename = record[2]
            total = record[3]
            correct = record[4]
            created_at = record[5]

            accuracy = correct / total * 100

            with st.container(border=True):

                st.markdown("**Quiz Completed**")

                st.text(filename)

                st.write(
                    f"Score: {correct}/{total} "
                    f"({accuracy:.1f}%)"
                )

                st.caption(f"{created_at} UTC")

def open_saved_document(document_id):

    st.session_state.document_source = "Open Saved Document"

    st.session_state.saved_document_id = document_id

def render_document_card(
    document_id,
    filename,
    created_at
):

    extension = filename.rsplit(".", 1)[-1].upper()

    colors = {
        "PDF": ("#DC2626", "#FEE2E2"),
        "PPTX": ("#EA580C", "#FFEDD5"),
        "TXT": ("#4F46E5", "#E0E7FF")
    }

    color, background = colors.get(
        extension,
        ("#475569", "#F1F5F9")
    )

    with st.container(border=True):

        st.markdown(
            f"""
            <div style="
                background: {background};
                color: {color};
                border-radius: 12px;
                padding: 14px;
                width: 72px;
                text-align: center;
                font-weight: bold;
            ">
                {extension if extension in colors else "FILE"}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.text(filename)

        st.caption(f"Added: {created_at} UTC")

        render_document_process(document_id)

        st.divider()

        col1, col2 = st.columns([3, 1])

        with col1:

            st.button(
                "Open Document",
                key=f"open_doc_{document_id}",
                on_click=open_saved_document,
                args=(document_id,),
                use_container_width=True
            )

        with col2:

            st.button(
                "🗑️",
                key=f"delete_doc_{document_id}",
                help="Delete Document",
                on_click=request_delete_document,
                args=(document_id,),
                use_container_width=True
            )

def render_document_library(documents):

    st.title("Document Library")

    if "libaray_success" in st.session_state:

        st.success(
            st.session_state.pop("library_success")
        )

    if "library_error" in st.session_state:

        st.error(
            st.session_state.pop("library_error")
        )

    render_delete_confirmation(documents)

    st.caption(
        "Access and organize your study materials."
    )

    st.metric(
        "Total Documents",
        len(documents)
    )

    search = st.text_input(
        "Search Documents",
        placeholder="Search by filename...",
        key="library_search"
    )

    filtered_documents = [
        document
        for document in documents
        if search.lower() in document[1].lower()
    ]

    if not documents:

        st.info(
            "Your library is empty. Upload a document to begin."
        )

        return

    if not filtered_documents:

        st.warning("No matching documents found.")

        return

    st.caption(
        f"Showing {len(filtered_documents)} "
        f"of {len(documents)} documents"
    )

    columns = st.columns(3)

    for index, document in enumerate(
        filtered_documents
    ):

        document_id, filename, created_at = document

        with columns[index % 3]:

            render_document_card(
                document_id,
                filename,
                created_at
            )

def request_delete_document(document_id):

    st.session_state.pending_delete = document_id

def cancel_delete_document():

    st.session_state.pending_delete = None

def confirm_delete_document(document_id):

    try:

        deleted = delete_document(document_id)

        if not deleted:

            st.session_state.library_error = (
                "Document not found"
            )

            return

        if (
            st.session_state.get("document_id")
            == document_id
        ):

            st.session_state.document_id = None
            st.session_state.document_text = ""

            st.session_state.document_source = (
                "Open Saved Document"
            )

            st.session_state.saved_document_id = None

        elif(
            st.session_state.get("saved_document_id")
            == document_id
        ):

            st.session_state.saved_document_id = None

        st.session_state.pending_delete = None

        st.session_state.library_success = (
            "Document deleted successfully."
        )

    except Exception as error:

        st.session_state.library_error = (
            f"Failed to delete document: {error}"
        )

def render_delete_confirmation(documents):

    pending = st.session_state.get(
        "pending_delete"
    )

    if pending is None:

        return

    document = next(
        (
            doc for doc in documents
            if doc[0] == pending
        ),
        None
    )

    if document is None:

        st.session_state.pending_delete = None
        return

    filename = document[1]

    with st.container(border=True):

        st.subheader("Delete Document?")

        st.text(filename)

        st.warning(
            "This will permanently delete this document"
            "and its associated learning records."
            "This action cannot be undone."
        )

        col1, col2 =st.columns(2)

        with col1:

            st.button(
                "Cancel",
                key="cancel_delete",
                on_click=cancel_delete_document
            )

        with col2:

            st.button(
                "Confirm Delete",
                key="confirm_delete",
                on_click=confirm_delete_document,
                args=(pending,)
            )

def render_document_process(document_id):

    stats = get_document_statistics(document_id)

    history = load_quiz_history(document_id)

    st.divider()

    st.caption("Latest Quiz Accuracy")

    if history:

        latest_quiz = history[0]

        total_questions = latest_quiz[3]
        correct_answers = latest_quiz[4]

        accuracy = (
            correct_answers
            / total_questions
            * 100
        )

        st.markdown(f"**{accuracy:.1f}%**")

    else:

        st.markdown("**N/A**")

    total = stats["total_flashcards"]

    mastered = stats["mastered_cards"]

    mastery_rate = (
        mastered / total
        if total > 0
        else 0.0
    )

    st.caption(
        f"Flashcard Mastery: {mastered}/{total}"
    )

    st.progress(mastery_rate)

    due = stats["due_cards"]

    if due > 0:

        st.caption(f"🕒 {due} cards due today")

    elif total > 0:

        st.caption("✅ All reviews completed")

    else:

        st.caption("No flashcards yet")

    if stats["has_notes"]:

        st.caption("✅ Study notes ready")

    else:

        st.caption("🗒️ No study notes yet")