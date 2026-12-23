# Test report

## Execution summary

The automated checks ran in a Linux x86-64 development workspace using Python 3.12.16 and SQLite 3.55.0. All **22 tests passed**. The checks use temporary files or in-memory databases. They do not alter the normal application file.

```bash
python -m unittest discover -s tests -v
```

The detailed Python output is in [test-results.txt](test-results.txt). The menu and HTTP checks use the actual program. The HTTP tests start a temporary server on the local loopback address and use real requests.

## Acceptance matrix

| Case | Input and expected result | Observed result |
| --- | --- | --- |
| Primary record | C101, Asha, J101 should save | Both rows were found |
| Application | C101 and J101 should produce A101 at Applied | Menu printed the expected ID and stage |
| Stage change | A101 to Screening | The updated stage was saved |
| Scheduling | A101, I101, 2026-01-05 10:00 should save | IV101 was stored. The stage became Interview |
| Conflicting time | A102 and I101 at the same time should fail | Error returned. Database dump remained identical |
| Independent booking | Another application and interviewer at the same time should save | Both interviews were present |
| Rescheduling | A conflicting edit should keep the original time | The earlier booking remained unchanged |
| Invalid input | Blank ID, invalid ID, invalid email, impossible date or time | Each test received a validation error |
| Duplicate | Repeat a candidate, job ID or application pair | Each duplicate was rejected |
| Missing record | UNKNOWN-999 | Menu reported no record and continued |
| Empty data | Report on a new database | Six zero counts |
| Edit and deletion | Update a job name, try removing a linked candidate | Joined name updated. Linked deletion failed |
| Rollback | Simulate a stage write failure after inserting an interview | No appointment remained. Stage stayed Applied |
| Restart | Close and reopen the saved database | Asha and the appointment remained |
| Backup and restore | Copy to two new files | Original, backup and restored database contents matched |
| CSV | Move one application to Offer and export | Offer 1 and Total 1 |
| Web interface | Serve assets, create and update records, reject duplicate time, export and cancel | Requests returned the expected records and counts |

## Additional checks

The Linux run script was used with the two applications and the booking conflict described in [Demo.md](Demo.md). The report showed one Applied and one Interview. The backup script copied the stopped database and restored it under a different name. Each file returned `ok` for the SQLite integrity check and zero foreign-key violations. A search in the restored menu returned C101, Asha, A101 and IV101.

JavaScript syntax checks passed for both script files. A separate development check ran the scripts in Node with simulated page elements and a live temporary Python server. It checked the overview, navigation by week, form submissions, conflict feedback, filtering, cancellation and report content. This extra development check is separate from the 22 Python tests.

## Defect and verification log

| Item | Finding | Resolution or remaining check |
| --- | --- | --- |
| UI-01 | Long navigation on narrow screens could hide the last links | The phone layout uses two rows. Check it on the demonstration device |
| UI-02 | An action inside a form could behave like a submit button | Non-save actions explicitly use the button type |
| ENV-01 | The available cloud browser could not connect to the isolated Python server | Server requests and JavaScript logic passed. Live visual checks remain |
| ENV-02 | The test host runs Linux | Windows launcher and PowerShell steps remain to be checked on Windows |

## Before the team demonstration

- Run the program on the approved lab machine and record the actual Python version.
- Open the browser, check the page on desktop and at phone width, and verify that the date picker, dialogs, tables and navigation are usable.
- Complete the valid and conflicting bookings. Check that the second form shows an error and no duplicate is saved.
- Save the real screenshots and the reviewed commit with your team's log. This report makes no claim of faculty approval, a public deployment or peer review.
