"""Integration tests for the two ways of using Shortlist."""
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from src import repository as repo, server


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = TemporaryDirectory()
        cls.path = Path(cls.folder.name) / "web.db"
        cls.site = server.make_server(cls.path, 0)
        cls.base = f"http://127.0.0.1:{cls.site.server_port}"
        cls.thread = Thread(target=cls.site.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.site.shutdown()
        cls.site.server_close()
        cls.thread.join()
        cls.folder.cleanup()

    def get(self, path):
        with urlopen(self.base + path, timeout=5) as response:
            return response.read()

    def post(self, action, **fields):
        request = Request(self.base + "/api/" + action, data=json.dumps(fields).encode(),
                          headers={"Content-Type": "application/json", "Origin": self.base})
        with urlopen(request, timeout=5) as response:
            return json.load(response)

    def test_static_files(self):
        for path in server.FILES:
            self.assertTrue(self.get(path))
        with self.assertRaises(HTTPError) as error:
            self.get("/data/shortlist.db")
        self.assertEqual(error.exception.code, 404)

    def test_web_workflow(self):
        self.post("add-candidate", candidate_id="C101", name="Asha")
        self.post("add-job", job_id="J101", title="Designer")
        self.post("apply", candidate_id="C101", job_id="J101")
        self.post("stage", application_id="A101", stage="Screening")
        self.post("schedule", application_id="A101", interviewer="I101", slot="2026-01-05 10:00")
        before = self.get("/api/data")
        with self.assertRaises(HTTPError) as error:
            self.post("schedule", application_id="A101", interviewer="I101", slot="2026-01-05 10:00")
        self.assertEqual(error.exception.code, 400)
        self.assertEqual(self.get("/api/data"), before)
        self.assertIn(b"Interview,1", self.get("/api/report.csv"))
        self.post("edit-candidate", candidate_id="C101", name="Asha Rao")
        self.post("edit-job", job_id="J101", title="Developer")
        self.post("schedule", interview_id="IV101", application_id="A101",
                  interviewer="I101", slot="2026-01-05 11:00")
        data = json.loads(self.get("/api/data"))
        row = data["interviews"][0]
        self.assertEqual((row["name"], row["title"], row["slot"]), ("Asha Rao", "Developer", "2026-01-05 11:00"))
        self.post("delete", table="interviews", code="IV101")
        self.assertEqual(json.loads(self.get("/api/data"))["interviews"], [])

    def test_reject_bad_data(self):
        with self.assertRaises(HTTPError) as error:
            self.post("add-candidate", candidate_id="C101", name=22)
        self.assertEqual(error.exception.code, 400)
        with self.assertRaises(HTTPError) as error:
            self.post("delete", table="other", code="C101")
        self.assertEqual(error.exception.code, 400)


class MenuTests(unittest.TestCase):
    def test_cli_and_restart(self):
        with TemporaryDirectory() as folder:
            db = Path(folder) / "cli.db"
            command = [sys.executable, str(repo.ROOT / "app.py"), "--cli", "--empty", "--db", str(db)]
            choices = ["1", "C101", "Asha", "J101", "4", "C101", "J101", "5", "A101", "2",
                       "6", "A101", "I101", "2026-01-05 10:00", "1", "7", "0"]
            first = run(command, input="\n".join(choices) + "\n", capture_output=True,
                        text=True, timeout=10, check=True)
            for expected in ["Candidate and job saved", "Application A101: applied",
                             "moved to Screening", "Interview scheduled", "Total        1"]:
                self.assertIn(expected, first.stdout)
            second = run(command, input="8\nC101\n8\nUNKNOWN-999\n0\n", capture_output=True,
                         text=True, timeout=10, check=True)
            self.assertIn("Asha", second.stdout)
            self.assertIn("2026-01-05 10:00", second.stdout)
            self.assertIn("Record not found", second.stdout)
