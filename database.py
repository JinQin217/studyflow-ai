import sqlite3
import json

from pathlib import Path
from contextlib import closing

DB_PATH = (
    Path(__file__).parent
    / "data"
    / "study_assistant.db"
)

def get_connection(db_path=None):

    if db_path is None:

        db_path = DB_PATH

    db_path = Path(db_path)

    db_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    conn = sqlite3.connect(db_path)

    conn.execute("PRAGMA foreign_keys = ON")

    return conn

def init_db(db_path=None):

    with closing(get_connection(db_path)) as conn, conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at DATETIME
                    DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS study_sessions (
                document_id TEXT PRIMARY KEY,
                state_json TEXT NOT NULL,
                updated_at DATETIME
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (document_id)
                    REFERENCES documents(document_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS quiz_history (
                attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id TEXT NOT NULL,
                total_questions INTEGER NOT NULL,
                correct_answers INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (document_id)
                    REFERENCES documents(document_id)
                    ON DELETE CASCADE
            )
        """)

def save_document(
    document_id,
    filename,
    content,
    db_path=None
):

    with closing(get_connection(db_path)) as conn, conn:

        conn.execute("""
            INSERT INTO documents (
                document_id,
                filename,
                content
            )
            VALUES (?, ?, ?)

            ON CONFLICT(document_id)
            DO UPDATE SET
                filename = excluded.filename,
                content = excluded.content
        """, (
            document_id,
            filename,
            content
        ))

def save_study_state(
    document_id,
    state,
    db_path=None
):

    state_json = json.dumps(
        state,
        ensure_ascii=False
    )

    with closing(get_connection(db_path)) as conn, conn:

        conn.execute("""
            INSERT INTO study_sessions (
                document_id,
                state_json
            )
            VALUES (?, ?)

            ON CONFLICT(document_id)
            DO UPDATE SET
                state_json = excluded.state_json,
                updated_at = CURRENT_TIMESTAMP
        """, (
            document_id,
            state_json
        ))

def load_study_state(
    document_id,
    db_path=None
):

    with closing(get_connection(db_path)) as conn:

        cursor = conn.execute("""
            SELECT state_json
            FROM study_sessions
            WHERE document_id = ?
        """, (document_id,))

        row = cursor.fetchone()

    if row is None:
        return None

    return json.loads(row[0])

def list_documents(db_path=None):

    with closing(get_connection(db_path)) as conn:

        cursor = conn.execute("""
            SELECT document_id, filename, created_at
            FROM documents
            ORDER BY created_at DESC
        """)

        return cursor.fetchall()

def get_document(
        document_id,
        db_path=None
):

    with closing(get_connection(db_path)) as conn:

        cursor = conn.execute("""
            SELECT document_id, filename, content
            FROM documents
            WHERE document_id = ?
        """, (document_id,))

        row = cursor.fetchone()

    if row is None:
        return  None

    return {
        "document_id": row[0],
        "filename": row[1],
        "content": row[2]
    }

def save_quiz_attempt(
    document_id,
    total_questions,
    correct_answers
):

    if total_questions <= 0:
        raise ValueError("Quiz must contain questions.")

    if not 0 <= correct_answers <= total_questions:
        raise ValueError("Invalid quiz score.")

    conn = get_connection()

    try:

        conn.execute("""
            INSERT INTO quiz_history (
                document_id,
                total_questions,
                correct_answers
            )
            VALUES (?, ?, ?)
        """, (
            document_id,
            total_questions,
            correct_answers
        ))

        conn.commit()

    finally:
        conn.close()

def load_quiz_history(document_id=None):

    conn = get_connection()

    try:

        query = """
            SELECT
                q.attempt_id,
                q.document_id,
                d.filename,
                q.total_questions,
                q.correct_answers,
                q.created_at
            FROM quiz_history q
            JOIN documents d
                ON q.document_id = d.document_id
        """

        params = ()

        if document_id is not None:

            query += " WHERE q.document_id = ?"
            params = (document_id,)

        query += " ORDER BY q.attempt_id DESC"

        return conn.execute(
            query,
            params
        ).fetchall()

    finally:
        conn.close()

def delete_document(document_id):

    conn = get_connection()

    try:

        conn.execute("""
            DELETE FROM quiz_history
            WHERE document_id = ?
        """, (document_id,))

        conn.execute("""
            DELETE FROM study_sessions
            WHERE document_id = ?
        """, (document_id,))

        cursor = conn.execute("""
            DELETE FROM documents
            WHERE document_id = ?
        """, (document_id,))

        conn.commit()

        return cursor.rowcount > 0

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()