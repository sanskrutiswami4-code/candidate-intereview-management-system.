"""Back up a database or restore a backup to a NEW file."""
import argparse
from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent.parent


def check(db):
    if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        raise ValueError("Database integrity check failed.")
    if db.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("A record has a missing link.")
    for table in ("candidates", "jobs", "applications", "interviews"):
        db.execute(f"SELECT 1 FROM {table} LIMIT 1")


def copy_db(source, destination):
    if not source.is_file():
        raise ValueError("Source database not found.")
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as original:
        check(original)
        destination.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive creation prevents overwriting the live database or any backup.
        destination.touch(exist_ok=False, mode=0o600)
        try:
            with closing(sqlite3.connect(destination)) as copy:
                original.backup(copy)
                check(copy)
        except (sqlite3.Error, ValueError):
            destination.unlink()
            raise


if __name__ == "__main__":
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=ROOT / "data" / "shortlist.db")
    parser.add_argument("destination", type=Path, nargs="?", default=ROOT / "backups" / f"{timestamp}.db")
    args = parser.parse_args()
    try:
        copy_db(args.source, args.destination)
        print("Verified copy:", args.destination.resolve())
    except (OSError, sqlite3.Error, ValueError) as error:
        raise SystemExit(f"Copy failed: {error}")
