import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from config import DB_PATH


def connect():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS enquiries (
            enquiry_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            student_question TEXT NOT NULL,
            category TEXT,
            state_json TEXT NOT NULL,
            approval_status TEXT DEFAULT 'not_required',
            final_response TEXT,
            email_verified INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            enquiry_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            action TEXT NOT NULL,
            details_json TEXT
        );
        CREATE TABLE IF NOT EXISTS documents (
            document_id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            stored_path TEXT NOT NULL,
            upload_timestamp TEXT NOT NULL,
            page_count INTEGER,
            chunk_count INTEGER,
            active INTEGER DEFAULT 1
        );
        """)


def create_enquiry(state):
    init_db()
    enquiry_id = state.get("enquiry_id") or str(uuid.uuid4())
    state["enquiry_id"] = enquiry_id
    with connect() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO enquiries
            (enquiry_id,timestamp,student_question,category,state_json,approval_status,final_response,email_verified)
            VALUES (?,?,?,?,?,?,?,?)""",
            (enquiry_id, utc_now(), state["student_question"], state.get("enquiry_category"),
             json.dumps(state, ensure_ascii=False), state.get("human_approval_status", "not_required"),
             state.get("final_response"), int(state.get("email_verified", False))),
        )
    return enquiry_id


def update_enquiry(state):
    init_db()
    with connect() as conn:
        conn.execute(
            """UPDATE enquiries SET category=?,state_json=?,approval_status=?,final_response=?,email_verified=?
            WHERE enquiry_id=?""",
            (state.get("enquiry_category"), json.dumps(state, ensure_ascii=False),
             state.get("human_approval_status", "not_required"), state.get("final_response"),
             int(state.get("email_verified", False)), state["enquiry_id"]),
        )


def get_enquiry(enquiry_id):
    init_db()
    with connect() as conn:
        row = conn.execute("SELECT * FROM enquiries WHERE enquiry_id=?", (enquiry_id,)).fetchone()
    if not row:
        return None
    return dict(row)


def list_enquiries(limit=100):
    init_db()
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM enquiries ORDER BY timestamp DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]


def audit(enquiry_id, action, details=None):
    init_db()
    with connect() as conn:
        conn.execute(
            "INSERT INTO audit_log (enquiry_id,timestamp,action,details_json) VALUES (?,?,?,?)",
            (enquiry_id, utc_now(), action, json.dumps(details or {}, ensure_ascii=False)),
        )


def document_record(document_id, filename, stored_path, page_count, chunk_count):
    init_db()
    with connect() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO documents
            (document_id,filename,stored_path,upload_timestamp,page_count,chunk_count,active)
            VALUES (?,?,?,?,?,?,1)""",
            (document_id, filename, str(stored_path), utc_now(), page_count, chunk_count),
        )


def list_documents():
    init_db()
    with connect() as conn:
        rows = conn.execute("SELECT * FROM documents WHERE active=1 ORDER BY upload_timestamp DESC").fetchall()
    return [dict(row) for row in rows]


def remove_document(document_id):
    init_db()
    with connect() as conn:
        conn.execute("UPDATE documents SET active=0 WHERE document_id=?", (document_id,))
