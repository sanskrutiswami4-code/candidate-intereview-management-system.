-- Deleting a parent is blocked while another record still uses its ID.
CREATE TABLE IF NOT EXISTS candidates (
    candidate_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    email TEXT NOT NULL DEFAULT '',
    created TEXT NOT NULL DEFAULT (date('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY NOT NULL,
    title TEXT NOT NULL,
    department TEXT NOT NULL DEFAULT '',
    created TEXT NOT NULL DEFAULT (date('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS applications (
    application_id TEXT PRIMARY KEY NOT NULL,
    candidate_id TEXT NOT NULL REFERENCES candidates(candidate_id),
    job_id TEXT NOT NULL REFERENCES jobs(job_id),
    stage TEXT NOT NULL DEFAULT 'Applied'
        CHECK (stage IN ('Applied','Screening','Interview','Offer','Hired','Rejected')),
    created TEXT NOT NULL DEFAULT (date('now', 'localtime')),
    UNIQUE (candidate_id, job_id)
);

CREATE TABLE IF NOT EXISTS interviews (
    interview_id TEXT PRIMARY KEY NOT NULL,
    application_id TEXT NOT NULL REFERENCES applications(application_id),
    interviewer TEXT NOT NULL,
    slot TEXT NOT NULL,
    mode TEXT NOT NULL,
    UNIQUE (interviewer, slot),
    UNIQUE (application_id, slot)
);
