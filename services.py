"""Rules shared by the Python menu and the website."""
import csv
import io
import sqlite3

from src import repository as repo
from src.models import Application, Candidate, Interview, Job, STAGES, identifier


def existing(db, table, code):
    row = repo.find(db, table, identifier(code))
    if row is None:
        raise ValueError(f"{code} not found.")
    return row


def add_candidate(db, candidate_id, name, email=""):
    candidate = Candidate(candidate_id, name, email)
    if repo.find(db, "candidates", candidate.candidate_id):
        raise ValueError("That candidate ID already exists.")
    with db:
        repo.add_candidate(db, candidate)
    return f"Candidate {candidate.candidate_id} saved."


def add_job(db, job_id, title, department=""):
    job = Job(job_id, title, department)
    if repo.find(db, "jobs", job.job_id):
        raise ValueError("That job ID already exists.")
    with db:
        repo.add_job(db, job)
    return f"Job {job.job_id} saved."


def add_pair(db, candidate_id, name, job_id):
    """Three-prompt shortcut for the exercise. Rename the job later if needed."""
    candidate = Candidate(candidate_id, name)
    job = Job(job_id, job_id)
    if repo.find(db, "candidates", candidate.candidate_id):
        raise ValueError("That candidate ID already exists.")
    with db:
        repo.add_candidate(db, candidate)
        if not repo.find(db, "jobs", job.job_id):
            repo.add_job(db, job)
    return "Candidate and job saved."


def edit_candidate(db, candidate_id, name, email=""):
    candidate = Candidate(candidate_id, name, email)
    existing(db, "candidates", candidate.candidate_id)
    with db:
        repo.update_candidate(db, candidate)
    return "Candidate updated."


def edit_job(db, job_id, title, department=""):
    job = Job(job_id, title, department)
    existing(db, "jobs", job.job_id)
    with db:
        repo.update_job(db, job)
    return "Job updated."


def create_application(db, candidate_id, job_id):
    code = repo.next_id(db, "applications", "A")
    application = Application(code, candidate_id, job_id)
    existing(db, "candidates", application.candidate_id)
    existing(db, "jobs", application.job_id)
    try:
        with db:
            repo.add_application(db, application)
    except sqlite3.IntegrityError:
        raise ValueError("This candidate has already applied for this job.") from None
    return f"Application {code}: applied"


def move_stage(db, application_id, stage):
    application = existing(db, "applications", application_id)
    if stage not in STAGES:
        raise ValueError("Choose a stage from the list.")
    with db:
        repo.set_stage(db, application["application_id"], stage)
    return f"Application {application['application_id']} moved to {stage}."


def schedule_interview(db, application_id, interviewer, slot, mode="Video", interview_id=""):
    editing = bool(interview_id)
    if editing:
        previous = existing(db, "interviews", interview_id)
        if previous["application_id"] != identifier(application_id):
            raise ValueError("Reschedule the original application or create a new interview.")
    else:
        interview_id = repo.next_id(db, "interviews", "IV")

    interview = Interview(interview_id, application_id, interviewer, slot, mode)
    application = existing(db, "applications", interview.application_id)
    if repo.has_conflict(db, interview):
        raise ValueError("This interviewer or application already has an interview at that time.")

    # Both changes succeed together. A failed booking must not move the stage.
    with db:
        repo.save_interview(db, interview, editing)
        if not editing and application["stage"] in ("Applied", "Screening"):
            repo.set_stage(db, interview.application_id, "Interview")
    return "Interview rescheduled." if editing else "Interview scheduled."


def remove(db, table, code):
    if table not in repo.KEYS:
        raise ValueError("Unknown record type.")
    code = identifier(code)
    existing(db, table, code)
    try:
        with db:
            repo.delete(db, table, code)
    except sqlite3.IntegrityError:
        raise ValueError("This record is in use. Remove its linked records first.") from None
    return f"{code} removed."


def search(db, table, query=""):
    query = query.strip().lower()
    records = repo.list_records(db, table)
    return [row for row in records if any(query in value.lower() for value in row.values())]


def pipeline_report(db):
    totals = repo.stage_counts(db)
    return {stage: totals.get(stage, 0) for stage in STAGES}


def report_csv(db):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Stage", "Applications"])
    counts = pipeline_report(db)
    writer.writerows(counts.items())
    writer.writerow(["Total", sum(counts.values())])
    return output.getvalue()
