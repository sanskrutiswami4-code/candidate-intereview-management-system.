# Shortlist

**Project 14 · Job Application and Interview Scheduler**

Shortlist helps a placement coordinator track candidates, jobs, applications, hiring stages and interview times. It has a Python terminal menu and a browser interface. Both read and write the same SQLite database. Use fictional data for this class project.

## Run in three steps

1. Extract the ZIP. Open the **Shortlist** folder that contains `app.py`.
2. Open a terminal in that folder. In VS Code, choose **Terminal → New Terminal**.
3. Run the command below with Python 3.10 or newer. On Windows you can also double-click **Start-Windows.bat**.

```bash
python app.py
```

The page opens at [http://127.0.0.1:8000](http://127.0.0.1:8000). Leave the terminal open while using the page. Press **Ctrl+C** to stop the server. Opening the HTML file by itself skips Python and cannot save data.

If your computer calls Python `py` on Windows or `python3` on Linux or macOS, substitute that command for `python` throughout this guide. Python includes all dependencies. The font, icons and frontend files are local. There is no package installation or internet step.

## Choose how to run it

| Goal | Command |
| --- | --- |
| Start the browser app | `python app.py` |
| Start the numbered menu in the assignment | `python app.py --cli` |
| Use another port | `python app.py --port 8080` |
| Practise in a new, empty file | `python app.py --empty --db data/practice.db` |
| Use the menu with that practice file | `python app.py --cli --db data/practice.db` |
| Run all automated tests | `python -m unittest discover -s tests -v` |

The first launch of `app.py` creates `data/shortlist.db` and loads fictional examples, unless you choose `--empty`. Example IDs start at 201 so you can still use C101, J101 and A101. The date of each example interview is set once when the file is created. If you start directly with `python src/main.py`, the menu opens the default database and creates a blank one if necessary.

**A safe reset** is to use a new name such as `data/practice2.db`. Existing files are always reused. The `--empty` flag never clears a database. For fresh example records, choose a new file without `--empty`.

## First demonstration

1. Add candidate **C101**, name **Asha**. Add job **J101**, title **Python Intern**.
2. Select **New application** and choose Asha and Python Intern. The first application is **A101**, with stage **Applied**.
3. Open the application row and save **Screening**.
4. Choose **Schedule interview**. Pick A101, interviewer **I101**, **5 January 2026**, **10:00**, **Video**. Open **Interviews** and filter by that date. The overview starts on the current date.
5. Add a second candidate, create their application for J101 and try the same interviewer and time. The second booking is rejected. Its application stays at Applied.
6. Open **Reports**, check the counts and download the CSV. Reopen the app with the same database to show that the data remains.

See [the rehearsal script](docs/Demo.md) for the numbered menu inputs and a short code explanation.

## Where to look

| File | Purpose |
| --- | --- |
| `app.py` | Chooses the interface, opens the database and loads samples on first use |
| `src/main.py` | Numbered menu, input prompts and printed output |
| `src/models.py` | Four Python classes and input validation |
| `src/services.py` | Application, scheduling, search and report rules |
| `src/repository.py`, `src/schema.sql` | SQLite queries, tables, keys and relationships |
| `src/server.py` | Connects browser requests to the same Python functions |
| `web/index.html`, `web/style.css` | Page layout, forms and responsive styling |
| `web/app.js`, `web/forms.js` | Draws lists and charts, filters records and submits forms |
| `data/demo.sql` | Fictional starting records |
| `tests/`, `scripts/` | Automated checks, Linux launcher and database copying |

## Project documents

- [User guide](docs/User-guide.md) covers everyday tasks and troubleshooting.
- [Requirements and backlog](docs/Requirements.md) lists stories, priorities and expected results.
- [Design and data dictionary](docs/Design.md) explains the program with one example.
- [Test report](docs/Test-report.md) records actual checks and remaining browser checks.
- [Runbook](docs/Runbook.md) covers Linux, backup, restore, logs and the lab plan.
- [Demonstration](docs/Demo.md) gives a five-minute walkthrough.
- [Contribution log](docs/Contributions.md) is blank for the team to record real work and reviews.

The project is designed for one computer. There is no login, public hosting, email delivery or automatic calendar integration. The local font is DM Sans, distributed under the [SIL Open Font License](web/OFL.txt).
