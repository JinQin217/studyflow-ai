import pytest
import database
from pathlib import Path
from contextlib import closing

@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):

    test_db_path = tmp_path / "test.db"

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

def test_save_and_load_document():

    database.save_document(
        "doc001",
        "BIOL102.txt",
        "DNA stores genetic information."
    )

    document = database.get_document("doc001")

    assert document is not None

    assert document["document_id"] == "doc001"

    assert document["filename"] == "BIOL102.txt"

    assert document["content"] == (
        "DNA stores genetic information."
    )

    assert len(database.list_documents()) == 1

def test_study_state():

    database.save_document(
        "doc001",
        "BIOL102.txt",
        "Biology content"
    )

    state = {
        "messages": [],
        "study_notes": "Introduction to DNA",
        "mastered_cards": [0, 1]
    }

    database.save_study_state("doc001", state)

    loaded = database.load_study_state("doc001")

    assert loaded == state

    state["mastered_cards"] = [0, 1, 2]

    database.save_study_state("doc001", state)

    updated = database.load_study_state("doc001")

    assert updated["mastered_cards"] == [0, 1, 2]

def test_quiz_history():

    database.save_document(
        "doc001",
        "BIOL102.txt",
        "Biology content"
    )

    database.save_quiz_attempt("doc001", 10, 6)

    database.save_quiz_attempt("doc001", 10, 8)

    database.save_quiz_attempt("doc001", 10, 10)

    history = database.load_quiz_history("doc001")

    assert len(history) == 3

    assert history[0][4] == 10

    assert history[1][4] == 8

    assert history[2][4] == 6

def test_delete_document():

    database.save_document(
        "doc001",
        "BIOL102.txt",
        "Biology content"
    )

    database.save_document(
        "doc002",
        "CISC121.txt",
        "Computer science content"
    )

    database.save_study_state(
        "doc001",
        {"study_notes": "Biology notes"}
    )

    database.save_quiz_attempt("doc001", 10, 8)

    database.save_quiz_attempt("doc002", 10, 9)

    assert database.delete_document("doc001") is True

    assert database.get_document("doc001") is None

    assert not database.load_study_state("doc001")

    assert database.load_quiz_history("doc001") == []

    assert database.get_document("doc002") is not None

    assert len(database.load_quiz_history("doc002")) == 1

def test_duplicate_document_preserves_history():

    database.save_document(
        "doc001",
        "BIOL102.txt",
        "Biology content"
    )

    database.save_quiz_attempt("doc001", 10, 9)

    database.save_study_state(
        "doc001",
        {"study_notes": "Important notes"}
    )

    database.save_document(
        "doc001",
        "BIOL102.txt",
        "Biology content"
    )

    assert len(database.list_documents()) == 1

    assert len(
        database.load_quiz_history("doc001")
    ) == 1

    assert database.load_study_state(
        "doc001"
    )["study_notes"] == "Important notes"