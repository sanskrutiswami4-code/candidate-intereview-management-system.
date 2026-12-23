# Five-minute demonstration

Use a fresh database to make the totals easy to explain. Run this from the Shortlist folder.

```bash
python app.py --cli --empty --db data/rehearsal.db
```

If that file already contains records, change its name in both commands below. For an actual team presentation, use your own tested examples and evidence.

## 1. Introduce the problem · 30 seconds

A placement coordinator needs to track which candidates applied for each job and prevent two interviews from being assigned to the same interviewer at the same time.

Show the numbered Python menu. Explain that the browser provides another way of using the same Python functions and SQLite file.

## 2. Save the records · 45 seconds

Select option **1**. Enter `C101`, `Asha`, `J101` on separate lines. Show the confirmation. Use **10** with `J101`, `Python Intern`, `Engineering` to give the job a readable title.

Select **4** and enter `C101` and `J101`. The output should read `Application A101: applied`. An application has its own ID because one candidate can apply for several jobs.

## 3. Book a time · 45 seconds

Select **5**, enter `A101`, then choose **2** for Screening. Select **6** and enter the following answers.

| Prompt | Answer |
| --- | --- |
| Application ID | A101 |
| Interviewer ID | I101 |
| Date and time | 2026-01-05 10:00 |
| Mode number | 1 |

Show **Interview scheduled**. Choose **8** and search for `C101`. Explain that the application now shows Interview. The code saved both changes in one database transaction.

## 4. Show the rejected booking · 60 seconds

1. Select **2**, enter `C102` and `Meera`, then press Enter to skip email.
2. Select **4**, enter `C102` and `J101`. This gives A102.
3. Select **6**. Enter `A102`, `I101`, `2026-01-05 10:00`, then `1`.
4. Point out the conflict message. Choose **7**. There are two applications. One is Applied and one is Interview. Search for `I101` to show there is only one meeting.

Explain that the interviewer and the start time together must be unique. Use the same two applications with a different time during practice to see a successful second booking.

## 5. Show persistence and reports · 60 seconds

Choose **0**. Start the browser with exactly the same database path.

```bash
python app.py --db data/rehearsal.db
```

Search **Applications** for Asha. In **Interviews**, choose 5 January 2026 to see the saved appointment. Open **Reports** and export the CSV. The two stage counts must match the menu. Stop the server with Ctrl+C.

## 6. Explain the code · 60 seconds

Open `src/services.py` at `schedule_interview`. Walk through these lines in your own words.

| Code to point to | What happens |
| --- | --- |
| `Interview(...)` | The class validates IDs, time and mode |
| `existing(...)` | The service verifies that the application exists |
| `repo.has_conflict(...)` | A query looks for a conflicting appointment |
| `with db:` | A failed update rolls back the booking |
| `repo.set_stage(...)` | An early-stage application moves to Interview |

Run `python -m unittest discover -s tests`. For a recovery demonstration, use the [runbook](Runbook.md) with `data/rehearsal.db` as the source. Explain the current limitation that only the start minute is checked. A future version could store end times to detect partial overlaps.
