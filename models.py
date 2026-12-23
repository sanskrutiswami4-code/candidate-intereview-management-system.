"""The four types of records used by both interfaces."""
from dataclasses import dataclass
from datetime import datetime
import re

STAGES = ("Applied", "Screening", "Interview", "Offer", "Hired", "Rejected")
MODES = ("Video", "Phone", "In person")


def required(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Enter a {label}.")
    if len(value.strip()) > 100:
        raise ValueError(f"The {label} must be at most 100 characters.")
    return value.strip()


def optional(value, label):
    if not isinstance(value, str) or len(value.strip()) > 100:
        raise ValueError(f"Use up to 100 characters for {label}.")
    return value.strip()


def identifier(value):
    code = required(value, "record ID").upper()
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9_-]{0,19}", code):
        raise ValueError("Use 1–20 letters, digits, hyphens or underscores. Start with a letter or digit.")
    return code


@dataclass
class Candidate:
    candidate_id: str
    name: str
    email: str = ""

    def __post_init__(self):
        self.candidate_id = identifier(self.candidate_id)
        self.name = required(self.name, "name")
        self.email = optional(self.email, "email")
        if self.email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", self.email):
            raise ValueError("Enter a valid email address or leave it empty.")


@dataclass
class Job:
    job_id: str
    title: str
    department: str = ""

    def __post_init__(self):
        self.job_id = identifier(self.job_id)
        self.title = required(self.title, "job title")
        self.department = optional(self.department, "department")


@dataclass
class Application:
    application_id: str
    candidate_id: str
    job_id: str
    stage: str = "Applied"

    def __post_init__(self):
        self.application_id = identifier(self.application_id)
        self.candidate_id = identifier(self.candidate_id)
        self.job_id = identifier(self.job_id)
        if self.stage not in STAGES:
            raise ValueError("Choose a stage from the list.")


@dataclass
class Interview:
    interview_id: str
    application_id: str
    interviewer: str
    slot: str
    mode: str = "Video"

    def __post_init__(self):
        self.interview_id = identifier(self.interview_id)
        self.application_id = identifier(self.application_id)
        self.interviewer = identifier(self.interviewer)
        try:
            time = datetime.strptime(self.slot, "%Y-%m-%d %H:%M")
        except (ValueError, TypeError):
            raise ValueError("Use a valid date and time, for example 2026-01-05 10:00.") from None
        self.slot = time.isoformat(" ", timespec="minutes")
        if self.mode not in MODES:
            raise ValueError("Choose a valid interview mode.")
