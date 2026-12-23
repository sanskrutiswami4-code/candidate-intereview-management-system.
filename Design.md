# How the code works

## Follow one application

Start with this call in `src/services.py`.

```python
create_application(db, "C101", "J101")
```

1. The menu reads two IDs. The browser sends the same two fields to `/api/apply`. Both reach `create_application`.
2. The repository tries A101, then A102 and so on until it finds a free ID. This simple loop suits a small class dataset. Deleted numbers may be reused.
3. The `Application` class cleans and validates the three IDs. Its default stage is Applied.
4. The service looks up C101 and J101. Missing parents produce a message before anything is written.
5. The repository inserts one row. A unique pair constraint catches a second application for the same job by the same candidate.
6. The menu prints the result. The browser requests the latest records and redraws the page.

## Program structure

```mermaid
flowchart TD
    M["Numbered menu"] --> S["Python services"]
    W["HTML, CSS and JavaScript"] --> H["Local HTTP server"]
    H --> S
    S --> V["Record classes and validation"]
    S --> R["Repository"]
    R --> D[("SQLite database")]
```

A **class** describes a type of record. An **object** is one particular record, such as `Candidate("C101", "Asha")`. Python's `@dataclass` creates the constructor from the field names. The `__post_init__` method runs after construction to check values. For example, a blank name raises `ValueError`, which the menu or server converts into a user message.

The four classes have separate responsibilities. An application links one candidate and one job. An interview belongs to an application. None of these four classes is a more specialised kind of another one, so inheritance would add little. The code uses these relationships through IDs. Editing a job title in one place updates what a joined query displays everywhere.

## Tables and keys

```mermaid
erDiagram
    CANDIDATES ||--o{ APPLICATIONS : submits
    JOBS ||--o{ APPLICATIONS : receives
    APPLICATIONS ||--o{ INTERVIEWS : has
    CANDIDATES {
        text candidate_id PK
        text name
        text email
        text created
    }
    JOBS {
        text job_id PK
        text title
        text department
        text created
    }
    APPLICATIONS {
        text application_id PK
        text candidate_id FK
        text job_id FK
        text stage
        text created
    }
    INTERVIEWS {
        text interview_id PK
        text application_id FK
        text interviewer
        text slot
        text mode
    }
```

A primary key uniquely identifies one row. A foreign key points to an existing row in another table. One candidate can submit many applications. One job can receive many applications. One application can have multiple interviews at different times.

### Data dictionary

All columns use SQLite TEXT. ID fields accept up to 20 characters. Names, job titles and optional descriptions accept up to 100 characters. Dates are stored in year-month-day order so sorting works as expected.

| Table | Column | Meaning and example |
| --- | --- | --- |
| candidates | candidate_id | Unique candidate ID, C101 |
| candidates | name | Required name, Asha |
| candidates | email | Optional contact, asha@example.com |
| jobs | job_id | Unique job ID, J101 |
| jobs | title | Required role, Python Intern |
| jobs | department | Optional team, Engineering |
| applications | application_id | Generated ID, A101 |
| applications | candidate_id, job_id | Existing C101 and J101. The combination is unique |
| applications | stage | Applied, Screening, Interview, Offer, Hired or Rejected |
| candidates, jobs, applications | created | Local creation date, YYYY-MM-DD |
| interviews | interview_id | Generated appointment ID, IV101 |
| interviews | application_id | Existing application, A101 |
| interviews | interviewer | Interviewer ID, I101. A separate interviewer profile is unnecessary here |
| interviews | slot | Local start minute, 2026-01-05 10:00 |
| interviews | mode | Video, Phone or In person |

## The double-booking rule

Suppose A101 already has an appointment with I101 at 10:00. A102 asks for I101 at 10:00. In `has_conflict`, the time matches and the interviewer matches, so the function returns true. The service raises an error before saving. The same rule also prevents booking one application with two interviewers at the same minute.

When rescheduling, the query ignores the interview being edited. Otherwise, changing only the mode would incorrectly count the original booking as a conflict. SQLite also enforces `UNIQUE(interviewer, slot)` and `UNIQUE(application_id, slot)`.

The service saves the interview and any automatic stage change inside one `with db:` block. A successful block commits the changes. An exception rolls them back. This is called a **transaction**. See `test_transaction_rollback` for a deliberately failed update.

## Data structures and reports

- A tuple holds the allowed stages in display order. A dictionary maps each stage to its count.
- The repository returns a list of dictionaries. Each dictionary represents one row. The browser receives these lists as JSON.
- A time-ordered list acts as the interview queue. SQLite sorts by slot and then interview ID. The earliest appointment appears first even if it was booked last.
- A SQL join combines names and titles from several tables. A grouped count aggregates current stages. Python fills any missing stage with zero.

For A101 at Interview and A102 at Applied, the pipeline has one Interview, one Applied and four zero counts. Its total is two applications. Adding a second interview for A101 at a different time does not increase this total.

## Browser connection

The browser reads `GET /api/data`. Form submissions use JSON and a matching action such as `POST /api/schedule`. The server routes that action to the service. The service returns a message or raises a validation error. `GET /api/report.csv` produces the same stage report as menu option 13.
