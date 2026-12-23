"""SQL lives here. A connection represents one open SQLite file."""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "shortlist.db"

# Only these fixed names may be used in a query. All values use ? placeholders.
KEYS = {
    "candidates": "candidate_id",
    "jobs": "job_id",
    "applications": "application_id",
    "interviews": "interview_id",
}


def connect(path=DEFAULT_DB):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript((ROOT / "src" / "schema.sql").read_text(encoding="utf-8"))
    return db


def find(db, table, code):
    key = KEYS[table]
    return db.execute(f"SELECT * FROM {table} WHERE {key} = ?", (code,)).fetchone()


def next_id(db, table, prefix):
    # The example IDs begin at 101. Demo records use a different range.
    number = 101
    while find(db, table, f"{prefix}{number}"):
        number += 1
    return f"{prefix}{number}"


def add_candidate(db, candidate):
    db.execute("INSERT INTO candidates(candidate_id, name, email) VALUES (?, ?, ?)",
               (candidate.candidate_id, candidate.name, candidate.email))


def add_job(db, job):
    db.execute("INSERT INTO jobs(job_id, title, department) VALUES (?, ?, ?)",
               (job.job_id, job.title, job.department))


def add_application(db, application):
    db.execute("""INSERT INTO applications(application_id, candidate_id, job_id, stage)
                  VALUES (?, ?, ?, ?)""", (application.application_id, application.candidate_id,
                                           application.job_id, application.stage))


def save_interview(db, interview, editing):
    values = (interview.application_id, interview.interviewer, interview.slot,
              interview.mode, interview.interview_id)
    if editing:
        db.execute("""UPDATE interviews SET application_id=?, interviewer=?, slot=?, mode=?
                      WHERE interview_id=?""", values)
    else:
        db.execute("""INSERT INTO interviews(application_id, interviewer, slot, mode, interview_id)
                      VALUES (?, ?, ?, ?, ?)""", values)


def update_candidate(db, candidate):
    db.execute("UPDATE candidates SET name=?, email=? WHERE candidate_id=?",
               (candidate.name, candidate.email, candidate.candidate_id))


def update_job(db, job):
    db.execute("UPDATE jobs SET title=?, department=? WHERE job_id=?",
               (job.title, job.department, job.job_id))


def set_stage(db, application_id, stage):
    db.execute("UPDATE applications SET stage=? WHERE application_id=?", (stage, application_id))


def delete(db, table, code):
    key = KEYS[table]
    db.execute(f"DELETE FROM {table} WHERE {key}=?", (code,))


def has_conflict(db, interview):
    # Ignore the current interview when changing its time.
    row = db.execute("""SELECT 1 FROM interviews
                        WHERE slot=? AND interview_id<>?
                        AND (interviewer=? OR application_id=?)""",
                     (interview.slot, interview.interview_id, interview.interviewer,
                      interview.application_id)).fetchone()
    return row is not None


def list_records(db, table):
    # Joins let the menu and browser show names instead of only IDs.
    queries = {
        "candidates": "SELECT * FROM candidates ORDER BY rowid DESC",
        "jobs": "SELECT * FROM jobs ORDER BY rowid DESC",
        "applications": """
            SELECT a.*, c.name, j.title FROM applications a
            JOIN candidates c ON a.candidate_id = c.candidate_id
            JOIN jobs j ON a.job_id = j.job_id
            ORDER BY a.created DESC, a.rowid DESC""",
        "interviews": """
            SELECT i.*, a.candidate_id, a.job_id, c.name, j.title FROM interviews i
            JOIN applications a ON i.application_id = a.application_id
            JOIN candidates c ON a.candidate_id = c.candidate_id
            JOIN jobs j ON a.job_id = j.job_id
            ORDER BY i.slot, i.interview_id""",
    }
    return [dict(row) for row in db.execute(queries[table])]


def stage_counts(db):
    return dict(db.execute("SELECT stage, COUNT(*) FROM applications GROUP BY stage"))
