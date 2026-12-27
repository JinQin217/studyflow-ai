from pathlib import Path
from contextlib import closing

import pytest
import database

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):

    test_db_path = tmp_path / "ui_test.db"

    monkeypatch.setattr(
        database,
        "DB_PATH",
        test_db_path
    )

    with closing(database.get_connection()) as conn:

        actual_path = conn.execute(
            "PRAGMA database_list"
        ).fetchone()[2]

    assert Path(actual_path).resolve() == test_db_path.resolve()

    database.init_db()

    assert database.list_documents() == []

def test_navigation():

    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=20
    )

    app.run()

    assert len(app.exception) == 0

    assert (
        app.session_state["active_page"]
        == "Learning Dashboard"
    )

    app.button(
        key="nav_Study Assistant"
    ).click().run()

    assert (
        app.session_state["active_page"]
        == "Study Assistant"
    )

    assert len(app.exception) == 0

    app.button(
        key="back_to_dashboard"
    ).click().run()

    assert (
        app.session_state["active_page"]
        == "Learning Dashboard"
    )

    assert len(app.exception) == 0

def find_button(app, label):

    return next(
        button
        for button in app.button
        if button.label == label
    )

def find_metric(app, label):

    return next(
        metric
        for metric in app.metric
        if metric.label == label
    )

def test_flashcard_review():

    document_id = "ui-test-001"

    database.save_document(
        document_id,
        "biology.txt",
        "DNA and RNA store genetic information."
    )

    database.save_study_state(
        document_id,
        {
            "flashcards": [
                {
                    "front": "What is DNA?",
                    "back": "Genetic material."
                },
                {
                    "front": "What is RNA?",
                    "back": "Ribonucleic acid."
                }
            ],
            "flashcard_index": 0,
            "flashcard_flipped": False,
            "mastered_cards": [],
            "review_records": {}
        }
    )

    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=20
    )

    app.run()

    assert len(app.exception) == 0

    app.button(
        key="nav_Study Assistant"
    ).click().run()

    app.button(
        key=f"open_doc_{document_id}"
    ).click().run()

    app.button(
        key="nav_Flashcards"
    ).click().run()

    assert len(app.exception) == 0

    assert int(
        find_metric(app, "Due Today").value
    ) == 2

    find_button(
        app,
        "Start Today's Review"
    ).click().run()

    find_button(
        app,
        "Flip Card"
    ).click().run()

    app.button(
        key=f"review_{document_id}_0_Good"
    ).click().run()

    assert len(app.exception) == 0

    assert int(
        find_metric(app, "Due Today").value
    ) == 1

    assert app.session_state["flashcard_index"] == 1

    find_button(
        app,
        "Flip Card"
    ).click().run()

    app.button(
        key=f"review_{document_id}_1_Easy"
    ).click().run()

    assert len(app.exception) == 0

    assert int(
        find_metric(app, "Due Today").value
    ) == 0

    assert len(
        app.session_state["mastered_cards"]
    ) == 2

    saved_state = database.load_study_state(
        document_id
    )

    assert len(saved_state["review_records"]) == 2

