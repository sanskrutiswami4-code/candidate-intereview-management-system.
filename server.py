"""Small local HTTP server. Only the listed files and actions are available."""
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
import sqlite3
from urllib.parse import urlsplit

from src import repository as repo, services
from src.models import MODES

WEB = repo.ROOT / "web"
FILES = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
    "/forms.js": ("forms.js", "text/javascript"),
    "/icons.svg": ("icons.svg", "image/svg+xml"),
    "/regular.ttf": ("DMSans_400Regular.ttf", "font/ttf"),
    "/bold.ttf": ("DMSans_700Bold.ttf", "font/ttf"),
    "/logo.svg": ("logo.svg", "image/svg+xml"),
}
ACTIONS = {
    "/api/add-candidate": services.add_candidate,
    "/api/edit-candidate": services.edit_candidate,
    "/api/add-job": services.add_job,
    "/api/edit-job": services.edit_job,
    "/api/apply": services.create_application,
    "/api/stage": services.move_stage,
    "/api/schedule": services.schedule_interview,
    "/api/delete": services.remove,
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        logging.info("%s %s", self.command, self.path.split("?")[0][:80])

    def reply(self, content, mime="application/json", status=200):
        if mime == "application/json":
            content = json.dumps(content)
        body = content if isinstance(content, bytes) else content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
        if mime == "text/csv":
            self.send_header("Content-Disposition", 'attachment; filename="pipeline.csv"')
        self.end_headers()
        self.wfile.write(body)

    def local_request(self):
        # The browser must be talking to this local app, not another website.
        host = self.headers.get("Host")
        port = self.server.server_port
        return (host in (f"127.0.0.1:{port}", f"localhost:{port}")
                and self.headers.get("Origin") in (None, f"http://{host}"))

    def do_GET(self):
        if not self.local_request():
            return self.reply({"error": "Only local access is allowed."}, status=403)
        path = urlsplit(self.path).path
        if path in FILES:
            filename, mime = FILES[path]
            return self.reply((WEB / filename).read_bytes(), mime)
        try:
            with closing(repo.connect(self.server.db_path)) as db:
                if path == "/api/data":
                    data = {table: repo.list_records(db, table) for table in repo.KEYS}
                    data["counts"] = services.pipeline_report(db)
                    data["modes"] = MODES
                    return self.reply(data)
                if path == "/api/report.csv":
                    return self.reply(services.report_csv(db), "text/csv")
        except sqlite3.Error:
            logging.exception("Reading database failed")
            return self.reply({"error": "Could not read the database."}, status=500)
        self.reply({"error": "Page not found."}, status=404)

    def do_POST(self):
        if not self.local_request() or self.headers.get_content_type() != "application/json":
            return self.reply({"error": "Use a local JSON request."}, status=403)
        action = ACTIONS.get(self.path)
        if not action:
            return self.reply({"error": "Unknown action."}, status=404)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                raise ValueError("Invalid form size.")
            fields = json.loads(self.rfile.read(size))
            if not isinstance(fields, dict) or not all(isinstance(v, str) for v in fields.values()):
                raise ValueError("Expected text fields.")
            with closing(repo.connect(self.server.db_path)) as db:
                message = action(db, **fields)
            self.reply({"message": message})
        except ValueError as error:
            self.reply({"error": str(error)}, status=400)
        except TypeError:
            self.reply({"error": "Check the form fields."}, status=400)
        except sqlite3.IntegrityError:
            self.reply({"error": "Record or time slot already in use. Refresh and try again."}, status=409)
        except sqlite3.Error:
            logging.exception("Saving failed")
            self.reply({"error": "Could not save. Check the database and try again."}, status=500)


def make_server(path, port):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.db_path = path
    return server
