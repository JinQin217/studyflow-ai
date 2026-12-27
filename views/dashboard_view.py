import streamlit as st

from database import load_quiz_history

from dashboard import (
    get_dashboard_statistics,
    get_quiz_statistics
)

from ui import render_study_tools


def render_dashboard():

    st.title("Your learning workspace")

    st.caption(
        "Track your process and review your study performance."
    )

    stats = get_dashboard_statistics()

    st.subheader("Study Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Documents",
            stats["total_documents"]
        )

    with col2:
        st.metric(
            "Questions Asked",
            stats["questions_asked"]
        )

    with col3:
        st.metric(
            "Document with Notes",
            stats["documents_with_notes"]
        )

    with col4:
        st.metric(
            "Due Today",
            stats["due_cards"]
        )

    st.divider()

    render_study_tools(
        load_quiz_history()
    )

    st.divider()
    
    st.subheader("Latest Quiz Performance per Document")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Questions Answered",
            stats["total_questions"]
        )

    with col2:
        st.metric(
            "Correct Answers",
            stats["correct_answers"]
        )

    with col3:
        st.metric(
            "Accuracy",
            f"{stats['quiz_accuracy']:.1f}%"
            if stats["total_questions"] > 0
            else "N/A"
        )

    st.progress(
        stats["quiz_accuracy"] / 100
    )

    st.divider()

    st.subheader("Flashcard Progress")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Flashcards",
            stats["total_flashcards"]
        )

    with col2:
        st.metric(
            "Mastered",
            stats["mastered_cards"]
        )

    with col3:
        st.metric(
            "Not Mastered",
            stats["total_flashcards"]
            - stats["mastered_cards"]
        )

    with col4:
        st.metric(
            "Mastery Rate",
            f"{stats['mastery_rate']:.1f}%"
        )

    st.progress(
        stats["mastery_rate"] / 100
    )

    st.divider()

    if stats["due_cards"] > 0:

        st.warning(
            f"You have {stats['due_cards']} flashcards "
            "due for review today."
        )

    elif stats["total_flashcards"] > 0:

        st.success("All scheduled reviews are completed!")

    else:

        st.info("Generate flashcards to start reviewing.")

    st.divider()

    st.subheader("Quiz History")

    history = load_quiz_history()

    document_choices = {
        record[1]:record[2]
        for record in history
    }

    selected_history_document = st.selectbox(
        "Filter by Document",
        options=["all"] + list(document_choices.keys()),
        format_func=lambda x: (
            "All Documents"
            if x == "all"
            else f"{document_choices[x]} ({x[:8]})"
        )
    )

    if selected_history_document != "all":

        history = [
            record
            for record in history
            if record[1] == selected_history_document
        ]

    quiz_stats = get_quiz_statistics(history)

    st.subheader("Quiz Analytics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Total Attempts",
            quiz_stats["total_attempts"]
        )

    with col2:

        st.metric(
            "Average Accuracy",
            f"{quiz_stats['average_accuracy']:.1f}%"
            if history else "N/A"
        )

    with col3:

        st.metric(
            "Best Accuracy",
            f"{quiz_stats['best_accuracy']:.1f}%"
            if history else "N/A"
        )

    with col4:

        st.metric(
            "Latest Accuracy",
            f"{quiz_stats['latest_accuracy']:.1f}%"
            if history else "N/A"
        )

    if len(history) >= 2:

        st.subheader("Performance Trend")

        chart_data = []

        for record in reversed(history):

            attempt_id = record[0]
            total_questions = record[3]
            correct_answers = record[4]

            chart_data.append({
                "Attempt": attempt_id,
                "Accuracy (%)": (
                    correct_answers / total_questions * 100
                )
            })

        st.line_chart(
            chart_data,
            x="Attempt",
            y="Accuracy (%)"
        )

    elif len(history) == 1:

        st.info(
            "Complete more quizzes to see your performance trend."
        )

    if history:

        history_data = []

        for record in history:

            (
                attempt_id,
                document_id,
                filename,
                total_questions,
                correct_answers,
                created_at
            ) = record

            accuracy = (
                correct_answers
                / total_questions
                * 100
            )

            history_data.append({
                "Attempt": attempt_id,
                "Document": filename,
                "Score": f"{correct_answers}/{total_questions}",
                "Accuracy": f"{accuracy:.1f}%",
                "Date (UTC)": created_at
            })

        st.dataframe(
            history_data,
            hide_index=True
        )

    else:

        st.info("No quiz history yet.")