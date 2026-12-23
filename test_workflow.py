"""Run with python -m unittest discover -s tests from the project folder."""
import csv
import io
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from scripts.copy_db import copy_db
from src import repository as repo, services as service
from src.models import Application, Candidate, Interview, Job, STAGES

SLOT = "2026-01-05 10:00"


class ModelTests(unittest.TestCase):
    def test_trim_and_uppercase_ids(self):
        self.assertEqual(Candidate(" c101 ", " Asha ").candidate_id, "C101")
        self.assertEqual(Job("j101", "Designer").job_id, "J101")
        self.assertEqual(Application("A101", "C101", "J101").stage, "Applied")

    def test_required_values(self):
        for code in ("", "  ", 101, "contains spaces", "@", "J" * 21):
            with self.subTest(code=code), self.assertRaises(ValueError):
                Candidate(code, "Asha")
        with self.assertRaises(ValueError):
            Candidate("C101", " ")
        with self.assertRaises(ValueError):
            Job("J101", "")
        with self.assertRaises(ValueError):
            Candidate("C101", "Asha", "bad-email")

    def test_invalid_optional_fields(self):
        with self.assertRaises(ValueError):
            Candidate("C101", "Asha", 123)
        with self.assertRaises(ValueError):
            Job("J101", "Designer", "a" * 101)

    def test_date_and_mode(self):
        for invalid in ("", "2026-02-29 10:00", "2026-01-05 24:00", "tomorrow"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                Interview("IV1", "A1", "I1", invalid)
        with self.assertRaises(ValueError):
            Interview("IV1", "A1", "I1", SLOT, "Unknown")
        self.assertEqual(Interview("IV1", "A1", "I1", "2028-02-29 0:00").slot, "2028-02-29 00:00")


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.db = repo.connect(":memory:")
        self.addCleanup(self.db.close)

    def make_application(self):
        service.add_pair(self.db, "C101", "Asha", "J101")
        return service.create_application(self.db, "C101", "J101")

    def test_empty_database(self):
        self.assertEqual(service.pipeline_report(self.db), dict.fromkeys(STAGES, 0))
        self.assertEqual(service.search(self.db, "candidates"), [])

    def test_plan_workflow(self):
        self.assertEqual(self.make_application(), "Application A101: applied")
        service.move_stage(self.db, "A101", "Screening")
        self.assertEqual(service.schedule_interview(self.db, "A101", "I101", SLOT), "Interview scheduled.")
        saved = service.search(self.db, "interviews", "C101")[0]
        self.assertEqual((saved["name"], saved["job_id"], saved["slot"]), ("Asha", "J101", SLOT))
        self.assertEqual(service.pipeline_report(self.db)["Interview"], 1)

    def test_duplicate_ids_and_pairs(self):
        self.make_application()
        with self.assertRaises(ValueError):
            service.add_candidate(self.db, "c101", "Other")
        with self.assertRaises(ValueError):
            service.add_job(self.db, "J101", "Other")
        with self.assertRaises(ValueError):
            service.create_application(self.db, "C101", "J101")
        self.assertEqual(len(repo.list_records(self.db, "applications")), 1)

    def test_missing_records(self):
        for table in repo.KEYS:
            with self.assertRaisesRegex(ValueError, "not found"):
                service.remove(self.db, table, "UNKNOWN-999")
        with self.assertRaises(ValueError):
            service.create_application(self.db, "C101", "J101")
        with self.assertRaises(ValueError):
            service.schedule_interview(self.db, "A101", "I101", SLOT)

    def test_no_partial_pair(self):
        with self.assertRaises(ValueError):
            service.add_pair(self.db, "C101", "Asha", " ")
        self.assertIsNone(repo.find(self.db, "candidates", "C101"))

    def test_conflict_preserves_every_record(self):
        self.make_application()
        service.add_candidate(self.db, "C102", "Dev")
        service.create_application(self.db, "C102", "J101")
        service.schedule_interview(self.db, "A101", "I101", SLOT)
        before = list(self.db.iterdump())
        with self.assertRaisesRegex(ValueError, "already"):
            service.schedule_interview(self.db, "A102", "i101", SLOT)
        self.assertEqual(before, list(self.db.iterdump()))
        service.schedule_interview(self.db, "A102", "I102", SLOT)
        self.assertEqual(len(repo.list_records(self.db, "interviews")), 2)

    def test_reschedule_and_cancel(self):
        self.make_application()
        service.schedule_interview(self.db, "A101", "I101", SLOT)
        with self.assertRaises(ValueError):
            service.schedule_interview(self.db, "A101", "I102", SLOT)
        service.schedule_interview(self.db, "A101", "I101", "2026-01-05 11:00", "Phone", "IV101")
        self.assertEqual(repo.find(self.db, "interviews", "IV101")["mode"], "Phone")
        with self.assertRaises(ValueError):
            service.remove(self.db, "applications", "A101")
        service.remove(self.db, "interviews", "IV101")
        self.assertEqual(repo.list_records(self.db, "interviews"), [])

    def test_reschedule_conflict_keeps_old_slot(self):
        self.make_application()
        service.schedule_interview(self.db, "A101", "I101", SLOT)
        service.schedule_interview(self.db, "A101", "I101", "2026-01-06 10:00")
        with self.assertRaises(ValueError):
            service.schedule_interview(self.db, "A101", "I101", SLOT, "Phone", "IV102")
        self.assertEqual(repo.find(self.db, "interviews", "IV102")["slot"], "2026-01-06 10:00")

    def test_transaction_rollback(self):
        self.make_application()
        # Force a failure in the second part of a booking to check rollback.
        self.db.execute("""CREATE TRIGGER fail_stage BEFORE UPDATE ON applications
                           BEGIN SELECT RAISE(ABORT, 'test failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            service.schedule_interview(self.db, "A101", "I101", SLOT)
        self.assertEqual(repo.list_records(self.db, "interviews"), [])
        self.assertEqual(service.pipeline_report(self.db)["Applied"], 1)

    def test_update_and_protected_delete(self):
        self.make_application()
        service.edit_job(self.db, "J101", "Analyst", "Data")
        service.edit_candidate(self.db, "C101", "Asha D'Souza")
        row = service.search(self.db, "applications", "analyst")[0]
        self.assertEqual(row["name"], "Asha D'Souza")
        for table, code in [("candidates", "C101"), ("jobs", "J101")]:
            with self.assertRaisesRegex(ValueError, "in use"):
                service.remove(self.db, table, code)
        service.remove(self.db, "applications", "A101")
        service.remove(self.db, "jobs", "J101")
        service.remove(self.db, "candidates", "C101")
        self.assertEqual(repo.list_records(self.db, "candidates"), [])

    def test_report_and_csv(self):
        self.make_application()
        service.move_stage(self.db, "A101", "Offer")
        with self.assertRaises(ValueError):
            service.move_stage(self.db, "A101", "Invalid")
        rows = list(csv.reader(io.StringIO(service.report_csv(self.db))))
        self.assertIn(["Offer", "1"], rows)
        self.assertEqual(rows[-1], ["Total", "1"])

    def test_demo_leaves_example_ids_free(self):
        self.db.executescript((repo.ROOT / "data/demo.sql").read_text(encoding="utf-8"))
        self.assertEqual(self.make_application(), "Application A101: applied")
        self.assertEqual(sum(service.pipeline_report(self.db).values()), 23)

    def test_date_order_with_several_interviews(self):
        self.make_application()
        service.schedule_interview(self.db, "A101", "I101", "2026-01-05 11:00")
        service.schedule_interview(self.db, "A101", "I101", SLOT)
        self.assertEqual(repo.list_records(self.db, "interviews")[0]["slot"], SLOT)


class FileTests(unittest.TestCase):
    def test_restart_backup_restore(self):
        with TemporaryDirectory() as folder:
            live = Path(folder) / "original.db"
            backup = Path(folder) / "copy.db"
            restored = Path(folder) / "restored.db"
            db = repo.connect(live)
            service.add_pair(db, "C101", "Asha", "J101")
            service.create_application(db, "C101", "J101")
            service.schedule_interview(db, "A101", "I101", SLOT)
            before = list(db.iterdump())
            db.close()
            copy_db(live, backup)
            copy_db(backup, restored)
            for path in (live, restored):
                db = repo.connect(path)
                self.assertEqual(before, list(db.iterdump()))
                db.close()
            with self.assertRaises(FileExistsError):
                copy_db(backup, live)
