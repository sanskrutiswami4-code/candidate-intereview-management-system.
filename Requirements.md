# Software requirements and prioritised backlog

## Problem and scope

A placement coordinator needs one place to answer three questions. Who applied for each job? What stage has each application reached? Is a particular interviewer free at the selected time?

The coordinator uses a single local computer. A student can demonstrate the same workflow from either the terminal or browser. The demonstration uses fictional candidates, jobs and interviews. The coordinator decides each stage. The software makes no hiring recommendations.

## User stories and acceptance criteria

Each row describes one coordinator action. The estimates are planning estimates in hours. They do not record student effort or completed days.

| ID | As a coordinator, I want to… | Acceptance criterion | Priority | Estimate |
| --- | --- | --- | --- | --- |
| 1 | Add a candidate | C101 and Asha save. A blank or repeated ID fails | Core | 2 |
| 2 | Register a job | J101 and its title save. A repeated job ID fails | Core | 2 |
| 3 | Connect a candidate to a job | The first C101 and J101 application becomes A101 at Applied | Core | 2 |
| 4 | Avoid invalid links | Unknown IDs and duplicate applications leave the data unchanged | Core | 1 |
| 5 | Move a hiring stage | Screening appears on the saved application and in the report | Core | 2 |
| 6 | Book an interview | A101, I101 and 2026-01-05 10:00 save successfully | Core | 3 |
| 7 | Prevent double bookings | A different application for I101 at the same minute is rejected | Core | 2 |
| 8 | Find a candidate | Searching C101 after applying shows Asha and the related application | Core | 2 |
| 9 | Correct details | Renaming a job updates the title displayed in related applications | Core | 2 |
| 10 | Remove unused records | A linked candidate is protected. An unused one can be deleted | Core | 2 |
| 11 | Review the pipeline | Every stage has a count, including zero. Their sum equals the number of applications | Core | 2 |
| 12 | Recover records | The same application and slot survive restart and a separate restore | Core | 3 |
| 13 | Reschedule or cancel | A valid change releases the old slot. A conflict preserves it | Useful | 2 |
| 14 | Export stage counts | A CSV includes column headings, six stages and the total | Useful | 1 |
| 15 | See my schedule in a browser | A date selection shows that day's interviews in time order | Useful | 4 |

## Main use case

The user creates a candidate and job. The application links them and starts at Applied. The user moves to Screening, chooses a time and submits a booking. Shortlist checks both IDs and the slot, saves the booking, updates the stage and shows the report.

**Conflict path.** A second application requests the same interviewer at the same minute. The user sees an error, the existing booking remains and the second application keeps its stage. The user can select another time or another interviewer.

**Missing record path.** A candidate or job ID is unknown. The user gets a message and can correct the ID or add the record.

## Quality and scope limits

- The project runs locally using Python 3.10+ and SQLite without downloaded packages.
- Parameterised queries handle values. Foreign keys protect relationships. A failed multi-step write rolls back.
- All test databases are temporary. The application stores records on disk between launches.
- A one-person classroom workflow is the target. Login, cloud infrastructure, real candidate information, interview duration, time-zone conversion, reminders and résumé processing are outside this version.
- Build the four records and their storage first, then application and scheduling actions. Both interfaces and the report depend on those actions. Run the checks and a recovery rehearsal before the demonstration.
