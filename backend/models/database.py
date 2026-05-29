"""
Database layer: SQLite schema initialization and connection management.
All tables are created here on first run.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../../database/db.sqlite3")


def get_connection():
    """Return a SQLite connection with row_factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they don't exist."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()

    # --- resumes ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resumes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            filename    TEXT NOT NULL,
            raw_text    TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- skills extracted from a resume ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS skills (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_id INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
            skill     TEXT NOT NULL
        )
    """)

    # --- skill gap analysis results ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS skill_gaps (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_id       INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
            job_role        TEXT NOT NULL,
            matched_skills  TEXT NOT NULL,   -- JSON list
            missing_skills  TEXT NOT NULL,   -- JSON list
            match_score     REAL NOT NULL,
            analyzed_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- interview questions generated for a session ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interview_sessions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_id   INTEGER REFERENCES resumes(id) ON DELETE SET NULL,
            job_role    TEXT NOT NULL,
            questions   TEXT NOT NULL,   -- JSON list of {type, question}
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- candidate answers to interview questions ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interview_answers (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  INTEGER NOT NULL REFERENCES interview_sessions(id) ON DELETE CASCADE,
            question    TEXT NOT NULL,
            answer      TEXT NOT NULL,
            answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- AI evaluation of each answer ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            answer_id   INTEGER NOT NULL REFERENCES interview_answers(id) ON DELETE CASCADE,
            score       REAL NOT NULL,
            feedback    TEXT NOT NULL,
            suggestions TEXT NOT NULL,
            evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- Whisper speech-to-text + filler word analysis ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS speech_analysis (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id      INTEGER REFERENCES interview_sessions(id) ON DELETE SET NULL,
            transcript      TEXT NOT NULL,
            filler_words    TEXT NOT NULL,   -- JSON {word: count}
            confidence_score REAL NOT NULL,
            word_count      INTEGER NOT NULL,
            analyzed_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Tables initialised.")
