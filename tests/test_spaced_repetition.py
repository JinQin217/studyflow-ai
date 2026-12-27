from datetime import date, timedelta

import pytest

from spaced_repetition import (
    schedule_review,
    get_due_cards
)

TODAY = date(2026, 12, 27)


@pytest.mark.parametrize(
    "rating, expected_interval",
    [
        ("Again", 0),
        ("Hard", 1),
        ("Good", 1),
        ("Easy", 3)
    ]
)
def test_review_rating(rating, expected_interval):

    result = schedule_review(
        None,
        rating,
        TODAY
    )

    assert result["interval"] == expected_interval

    assert result["review_count"] == 1

    expected_date = TODAY + timedelta(
        days=expected_interval
    )

    assert result["next_review"] == expected_date.isoformat()

def test_due_cards():

    flashcards = [
        {"front": "Question 1", "back": "Answer 1"},
        {"front": "Question 2", "back": "Answer 2"},
        {"front": "Question 3", "back": "Answer 3"}
    ]

    records = {}

    assert get_due_cards(
        flashcards,
        records,
        TODAY
    ) == [0, 1, 2]

    records["0"] = schedule_review(
        None,
        "Good",
        TODAY
    )

    assert get_due_cards(
        flashcards,
        records,
        TODAY
    ) == [1, 2]

    records["1"] = schedule_review(
        None,
        "Easy",
        TODAY
    )

    assert get_due_cards(
        flashcards,
        records,
        TODAY
    ) == [2]

    records["2"] = schedule_review(
        None,
        "Hard",
        TODAY
    )

    assert get_due_cards(
        flashcards,
        records,
        TODAY
    ) == []

def test_again_remains_due():

    flashcards = [{"front": "Q", "back": "A"}]

    records = {
        "0": schedule_review(None, "Again", TODAY)
    }

    assert get_due_cards(
        flashcards,
        records,
        TODAY
    ) == [0]


def test_maximum_interval():

    record = {"level": 4, "review_count": 5}

    result = schedule_review(
        record,
        "Easy",
        TODAY
    )

    assert result["level"] == 4
    assert result["interval"] == 30
    assert result["review_count"] == 6


def test_invalid_rating():

    with pytest.raises(ValueError):

        schedule_review(
            None,
            "Invalid",
            TODAY
        )