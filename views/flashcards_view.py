import streamlit as st

from ai_service import generate_flashcards

from spaced_repetition import (
    schedule_review,
    get_due_cards
)

from study_state import save_current_study_state
from error_handler import get_error_message

def rate_flashcard(card_index, rating, expected_document_id):

    if st.session_state.document_id != expected_document_id:

        return

    cards = st.session_state.flashcards

    records = st.session_state.review_records

    old_record = records.get(str(card_index))

    new_record = schedule_review(
        old_record,
        rating
    )

    records[str(card_index)] = new_record

    if rating in ["Good", "Easy"]:

        st.session_state.mastered_cards.add(card_index)

    else:

        st.session_state.mastered_cards.discard(card_index)

    remaining_cards = get_due_cards(
        cards,
        records
    )

    if remaining_cards:

        st.session_state.flashcard_index = next(
            (
                i for i in remaining_cards
                if i > card_index
            ),
            remaining_cards[0]
        )

    else:

        st.session_state.daily_review_document_id = None

    st.session_state.flashcard_flipped = False

    save_current_study_state()

    print(
        f"Card {card_index + 1} | "
        f"Rating: {rating} | "
        f"Next review: {new_record['next_review']} | "
        f"Due cards: {remaining_cards}",
        flush=True
    )

def render_flashcards(document_text, document_id):

    st.header("Flashcards")

    number_of_cards = st.selectbox(
        "Number of Flashcards",
        [5, 10, 15, 20, 30]
    )

    if st.button("Generate Flashcards"):

        try:
            with st.spinner("Generating flashcards..."):

                st.session_state.flashcards = generate_flashcards(
                    document_text,
                    number_of_cards
                )

            st.session_state.flashcard_index = 0
            st.session_state.flashcard_flipped = False
            st.session_state.mastered_cards = set()
            st.session_state.review_records = {}

        except Exception as error:
            st.error(get_error_message(error))

    if st.session_state.flashcards:

        cards = st.session_state.flashcards

        total = len(cards)
        mastered = len(st.session_state.mastered_cards)
            
        due_cards = get_due_cards(
            cards,
            st.session_state.review_records
        )

        review_mode = (
            st.session_state.get("daliy_review_document_id")
            == document_id
        )

        if review_mode:

            if not due_cards:

                st.session_state.daily_review_document_id = None
                review_mode = False

            elif st.session_state.flashcard_index not in due_cards:

                st.session_state.flashcard_index = due_cards[0]
                st.session_state.flashcard_flipped = False

        index = st.session_state.flashcard_index

        current_card = cards[index]

        col_a, col_b, col_c = st.columns(3)

        col_a.metric("Total Cards", total)

        col_b.metric("Mastered", mastered)

        col_c.metric("Due Today", len(due_cards))

        if st.button(
            "Start Today's Review",
            disabled=not due_cards or review_mode
        ):

            st.session_state.daily_review_document_id = document_id
            st.session_state.flashcard_index = due_cards[0]
            st.session_state.flashcard_flipped = False

            save_current_study_state()
            st.rerun()

        if review_mode:

            st.info(
                f"Daily Review Mode - "
                f"{len(due_cards)} cards remaining"
            )

            if st.button("Exit Daily Review"):

                st.session_state.daily_review_document_id = None

                st.rerun()

        if not due_cards:

            st.success("All reviews completed for today!")

        st.write(f"Card {index + 1} / {total}")

        st.progress(mastered / total)

        st.caption(f"Mastered: {mastered}/{total}")

        with st.container(border=True):

            if st.session_state.flashcard_flipped:

                st.caption("ANSWER")
                st.markdown(current_card["back"])

            else:

                st.caption("QUESTION")
                st.subheader(current_card["front"])

        if st.button("Flip Card"):

            st.session_state.flashcard_flipped = (
                not st.session_state.flashcard_flipped
            )

            save_current_study_state()
            st.rerun()

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Previous Card",
                disabled=review_mode or index == 0
            ):

                st.session_state.flashcard_index -= 1
                st.session_state.flashcard_flipped = False
                save_current_study_state()
                st.rerun()

        with col2:

            if st.button(
                "Next Card",
                disabled=review_mode or index == total - 1
            ):

                st.session_state.flashcard_index += 1
                st.session_state.flashcard_flipped = False
                save_current_study_state()
                st.rerun()

        rating_columns = st.columns(4)

        ratings = ["Again", "Hard", "Good", "Easy"]

        for column, rating in zip(
            rating_columns,
            ratings
        ):

            with column:

                st.button(
                    rating,
                    key=f"review_{document_id}_{index}_{rating}",
                    disabled=not (
                        st.session_state.flashcard_flipped
                    ),
                    on_click=rate_flashcard,
                    args=(index, rating, document_id),
                    use_container_width=True
                )

        current_record = (
            st.session_state.review_records.get(
                str(index)
            )
        )

        if current_record:

            st.caption(
                "Next Review: "
                f"{current_record['next_review']}"
            )

            st.caption(
                "Review Count: "
                f"{current_record['review_count']}"
            )

        else:

            st.caption("New Card — Not reviewed yet.")

        if index in st.session_state.mastered_cards:

            st.success("You have mastered this card.")

        if mastered == total:

            st.success("Congratulations! All cards mastered!")

        if st.button("Reset Flashcard Progress"):

            st.session_state.mastered_cards = set()
            st.session_state.review_records = {}
            st.session_state.flashcard_index = 0
            st.session_state.flashcard_flipped = False

            save_current_study_state()

            st.rerun()