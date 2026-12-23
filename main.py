"""Numbered command-line menu. Start with python app.py --cli."""
from pathlib import Path
import sqlite3
import sys

# Allow the menu to be started directly with python src/main.py.
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


from src import services
from src.models import MODES, STAGES
from src.repository import KEYS, connect

MENU = """
SHORTLIST  |  Job Application and Interview Scheduler
 1. Add candidate and job         8. List or search
 2. Add candidate                 9. Edit candidate
 3. Add job                      10. Edit job
 4. Create application           11. Reschedule interview
 5. Move hiring stage            12. Delete record
 6. Schedule interview           13. Export pipeline CSV
 7. Pipeline report               0. Exit"""


def ask(label):
    return input(label + ": ").strip()


def choose(options):
    for number, item in enumerate(options, 1):
        print(number, item)
    number = ask("Number")
    if number not in [str(i) for i in range(1, len(options) + 1)]:
        raise ValueError("Choose a number from the list.")
    return options[int(number) - 1]


def show_records(db):
    query = ask("Search by ID, name, title or stage (Enter for all)")
    found = False
    for table in KEYS:
        rows = services.search(db, table, query)
        if rows:
            found = True
            print("\n" + table.upper())
            print(" | ".join(rows[0].keys()))
            for row in rows:
                print(" | ".join(row.values()))
    if not found:
        print("Record not found.")


def book(db, reschedule=False):
    interview_id = ""
    if reschedule:
        interview_id = ask("Interview ID")
        old = services.existing(db, "interviews", interview_id)
        application_id = old["application_id"]
    else:
        application_id = ask("Application ID")
    interviewer = ask("Interviewer ID")
    slot = ask("Date and time (YYYY-MM-DD HH:MM)")
    mode = choose(MODES)
    return services.schedule_interview(db, application_id, interviewer, slot, mode, interview_id)


def handle(db, choice):
    if choice == "1":
        return services.add_pair(db, ask("Candidate ID"), ask("Name"), ask("Job ID"))
    if choice == "2":
        return services.add_candidate(db, ask("Candidate ID"), ask("Name"), ask("Email (optional)"))
    if choice == "3":
        return services.add_job(db, ask("Job ID"), ask("Title"), ask("Department (optional)"))
    if choice == "4":
        return services.create_application(db, ask("Candidate ID"), ask("Job ID"))
    if choice == "5":
        return services.move_stage(db, ask("Application ID"), choose(STAGES))
    if choice == "6":
        return book(db)
    if choice == "7":
        counts = services.pipeline_report(db)
        for stage, count in counts.items():
            print(f"{stage:12} {count}")
        print(f"Total        {sum(counts.values())}")
    elif choice == "8":
        show_records(db)
    elif choice == "9":
        return services.edit_candidate(db, ask("Candidate ID"), ask("New name"), ask("Email (optional)"))
    elif choice == "10":
        return services.edit_job(db, ask("Job ID"), ask("New title"), ask("Department (optional)"))
    elif choice == "11":
        return book(db, reschedule=True)
    elif choice == "12":
        table = choose(list(KEYS))
        code = ask("ID to delete")
        row = services.existing(db, table, code)
        print(" | ".join(row))
        if ask("Type YES to delete") == "YES":
            return services.remove(db, table, code)
        return "Deletion cancelled."
    elif choice == "13":
        path = Path(ask("New CSV filename") or "pipeline.csv")
        with path.open("x", encoding="utf-8", newline="") as file:
            file.write(services.report_csv(db))
        return f"Report saved to {path}."
    else:
        print("Choose an option from 0 to 13.")


def run(db):
    while True:
        try:
            print(MENU)
            choice = ask("Option")
            if choice == "0":
                break
            message = handle(db, choice)
            if message:
                print(message)
        except (ValueError, sqlite3.Error, OSError) as error:
            print("Error:", error)
        except (KeyboardInterrupt, EOFError):
            break
    print("Goodbye!")


if __name__ == "__main__":
    from contextlib import closing
    with closing(connect()) as connection:
        run(connection)
