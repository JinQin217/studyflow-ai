import streamlit as st

from ai_service import generate_quiz
from database import save_quiz_attempt
from study_state import save_current_study_state
from error_handler import get_error_message


def render_quiz(document_text, document_id):

    st.header("AI Quiz Generator")

    col1, col2 = st.columns(2)

    with col1:
        number_of_questions = st.selectbox(
            "Number of Questions",
            [5, 10, 15, 20]
        )

    with col2:
        difficulty = st.selectbox(
            "Difficulty",
            ["Easy", "Medium", "Hard"]
        )

    if st.button("Generate Quiz"):
        
        try:
            
            with st.spinner("Generating quiz..."):

                st.session_state.quiz = generate_quiz(
                    document_text,
                    number_of_questions,
                    difficulty
                )

            st.session_state.quiz_answers = None
            st.session_state.quiz_version += 1

        except Exception as error:
            st.error(get_error_message(error))

    if st.session_state.quiz:

        if st.session_state.quiz_answers is None:
            
            answers = []

            with st.form("quiz_form"):

                for i, question in enumerate(
                    st.session_state.quiz
                ):

                    st.markdown(
                        f"**Question {i + 1}: "
                        f"{question['question']}**"
                    )

                    options = question["options"]

                    answer = st.radio(
                        "Select your answer",
                        options=range(4),
                        format_func=lambda x: (
                            f"{'ABCD'[x]}. {options[x]}"
                        ),
                        index=None,
                        key=(
                            f"quiz_"
                            f"{st.session_state.quiz_version}_{i}"
                        ),
                        label_visibility="collapsed"
                    )

                    answers.append(answer)

                    st.divider()

                submitted = st.form_submit_button(
                    "Submit Quiz"
                )

            if submitted:

                if None in answers:
                    st.warning("Please answer every question.")

                else:

                    quiz = st.session_state.quiz

                    total_questions = len(quiz)

                    correct_answers = sum(
                        answer == question["correct_answer"]
                        for question, answer in zip(quiz, answers)
                    )

                    try:

                        save_quiz_attempt(
                            document_id,
                            total_questions,
                            correct_answers
                        )

                    except Exception as error:

                        st.error(
                            get_error_message(error, context="database")
                        )

                    else:

                        st.session_state.quiz_answers = answers

                        save_current_study_state()

                        st.rerun()

    if (
        st.session_state.quiz
        and st.session_state.quiz_answers is not None
    ):

        score = 0
        quiz = st.session_state.quiz
        answers = st.session_state.quiz_answers

        for question, answer in zip(quiz, answers):

            if answer == question["correct_answer"]:
                score += 1

        total = len(quiz)
        percentage = score / total * 100

        st.subheader("Quiz Results")

        st.metric(
            "Score",
            f"{score}/{total}"
        )

        st.metric(
            "Accuracy",
            f"{percentage:.1f}%"
        )

        st.progress(score / total)

        for i, question in enumerate(quiz):

            correct = question["correct_answer"]
            selected = answers[i]

            st.markdown(
                f"**Question {i + 1}: "
                f"{question['question']}**"
            )

            if selected == correct:
                st.success("Correct!")

            else:
                st.error("Incorrect")
                st.write(
                    "Your answer:",
                    question["options"][selected]
                )

            st.write(
                "Correct answer:",
                question["options"][correct]
            )

            st.write(
                "Explanation:",
                question["explanation"]
            )

            st.divider()

        if st.button("Retake Quiz"):

            st.session_state.quiz_answers = None
            st.session_state.quiz_version += 1
            save_current_study_state()
            st.rerun()