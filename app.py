"""Start here. Run python app.py for the browser or add --cli for the menu."""
import argparse
from contextlib import closing
import logging
from pathlib import Path
import sqlite3
import webbrowser

from src import main, repository, server


def start():
    parser = argparse.ArgumentParser(description="Shortlist hiring scheduler")
    parser.add_argument("--cli", action="store_true", help="show the terminal menu")
    parser.add_argument("--db", type=Path, default=repository.DEFAULT_DB, help="SQLite file")
    parser.add_argument("--empty", action="store_true", help="skip examples when creating a new file")
    parser.add_argument("--port", type=int, default=8000, help="browser port")
    parser.add_argument("--no-browser", action="store_true", help="do not launch a browser")
    args = parser.parse_args()
    path = args.db.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=path.parent / "shortlist.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    new_file = not path.exists()
    print("Database:", path)
    logging.info("Starting %s", "menu" if args.cli else "browser interface")
    with closing(repository.connect(path)) as db:
        if new_file and not args.empty:
            demo = repository.ROOT / "data" / "demo.sql"
            db.executescript(demo.read_text(encoding="utf-8"))
            print("Loaded fictional examples.")
        if args.cli:
            return main.run(db)

    with server.make_server(path, args.port) as site:
        url = f"http://127.0.0.1:{site.server_port}"
        print("Open", url, "in your browser. Press Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        site.serve_forever()


if __name__ == "__main__":
    try:
        start()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    except (sqlite3.Error, OSError, OverflowError) as error:
        raise SystemExit(f"Cannot start Shortlist: {error}")
