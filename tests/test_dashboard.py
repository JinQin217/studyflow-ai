import pytest
import dashboard

from dashboard import get_quiz_statistics

def test_quiz_statistics():

    history = [
        (3, "doc001", "BIOL102.txt", 10, 9, ""),
        (2, "doc001", "BIOL102.txt", 5, 3, ""),
        (1, "doc001", "BIOL102.txt", 10, 10, "")
    ]

    stats = get_quiz_statistics(history)

    assert stats["total_attempts"] == 3

    assert stats["average_accuracy"] == pytest.approx(
        (90 + 60 + 100) / 3
    )

    assert stats["best_accuracy"] == 100

    assert stats["latest_accuracy"] == 90

def test_empty_quiz_history():

    stats = get_quiz_statistics([])

    assert stats["total_attempts"] == 0
    assert stats["average_accuracy"] == 0
    assert stats["best_accuracy"] == 0
    assert stats["latest_accuracy"] == 0

def test_dashboard_statistics(monkeypatch):

    documents = [
        ("doc001", "Biology.txt", ""),
        ("doc002", "Math.txt", "")
    ]

    states = {
        "doc001": {
            "messages": [
                {"role": "user", "content": "What is DNA?"},
                {"role": "assistant", "content": "Genetic material"}
            ],
            "study_notes": "Biology notes",
            "quiz": [
                {"correct_answer": 0},
                {"correct_answer": 1}
            ],
            "quiz_answers": [0, 0],
            "flashcards": [{}, {}],
            "mastered_cards": [0],
            "review_records": {
                "0": {
                    "next_review": "9999-12-31"
                }
            }
        },

        "doc002": {
            "flashcards": [{}],
            "mastered_cards": [],
            "review_records": {}
        }
    }

    monkeypatch.setattr(
        dashboard,
        "list_documents",
        lambda: documents
    )

    monkeypatch.setattr(
        dashboard,
        "load_study_state",
        lambda document_id: states[document_id]
    )

    stats = dashboard.get_dashboard_statistics()

    assert stats["total_documents"] == 2
    assert stats["questions_asked"] == 1
    assert stats["documents_with_notes"] == 1

    assert stats["total_questions"] == 2
    assert stats["correct_answers"] == 1
    assert stats["quiz_accuracy"] == 50

    assert stats["total_flashcards"] == 3
    assert stats["mastered_cards"] == 1
    assert stats["due_cards"] == 2

    assert stats["mastery_rate"] == pytest.approx(
        100 / 3
    )

def test_empty_dashboard(monkeypatch):

    monkeypatch.setattr(
        dashboard,
        "list_documents",
        lambda: []
    )

    stats = dashboard.get_dashboard_statistics()

    assert stats["total_documents"] == 0
    assert stats["total_questions"] == 0
    assert stats["quiz_accuracy"] == 0
    assert stats["total_flashcards"] == 0
    assert stats["mastery_rate"] == 0
    assert stats["due_cards"] == 0