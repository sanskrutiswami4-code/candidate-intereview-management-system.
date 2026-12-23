# Local operation and recovery

## Linux and WSL

From the extracted project folder, check the installed tools and run the menu. Python 3.10 or newer is sufficient. Git is necessary only for team version control.

```bash
python3 --version
git --version
chmod +x scripts/run.sh scripts/backup.sh
./scripts/run.sh
```

The script changes to the project folder. Relative paths passed to the scripts start there. Run `python3 app.py --no-browser` to start the local web server without opening a new window. Use the address printed in the terminal on that computer. An optional isolated environment can be created with `python3 -m venv .venv`. The project needs no pip packages.

## Backup and restore exercise

Stop the server with Ctrl+C and leave the menu using 0. Start with a database that you have already used. Choose two unused destination names. The following commands create a backup and restore it into a separate working file.

```bash
./scripts/backup.sh data/shortlist.db backups/demo.db
./scripts/backup.sh backups/demo.db data/restored.db
./scripts/run.sh --db data/restored.db
```

On Windows, use PowerShell in the same project folder.

```powershell
python scripts/copy_db.py data/shortlist.db backups/demo.db
python scripts/copy_db.py backups/demo.db data/restored.db
python app.py --cli --db data/restored.db
```

In the restored menu, choose 8 and type a candidate ID that existed in the original database. Compare the name, application, stage and interview time. The copy utility checks database integrity, expected tables and foreign keys before and after copying. A destination that already exists is refused. With no arguments, the utility backs up the default database using a timestamped filename under `backups/`.

To view the restored file in the browser, start `python app.py --db data/restored.db`. Keep the original until you have checked the copy.

## Logs and common failures

The normal launcher writes `shortlist.log` beside the chosen database. The browser server logs the request method and path. Form bodies are excluded. The menu shows validation errors in the terminal. If a script fails, check the printed message, the source filename and the destination's write permissions.

```bash
ls -l scripts/*.sh
tail -n 10 data/shortlist.log
ps -ef | grep '[a]pp.py'
python3 -m unittest discover -s tests -v
```

## Classroom deployment plan

The recommended demonstration uses one instructor-approved Linux or Windows lab computer, a normal user account and fictional data. This package has been tested in a Linux development workspace. Faculty approval and campus deployment must be recorded by the team.

1. Extract a clean copy into a writable folder. Record the computer, Python version and reviewed Git commit.
2. Run the automated tests. Start the menu or browser with a fresh test database. Keep the server on 127.0.0.1. Do not open firewall ports or share the database.
3. Follow the valid and invalid cases in the demonstration. Record actual results, a screenshot of the local page or menu and the reviewer.
4. Back up and restore to a separate file. Stop the server, close the menu, retain the evidence required by faculty and remove disposable copies in accordance with lab policy.

The lab route creates no cloud resources or cloud charges. If faculty requires a cloud exercise, agree the sandbox, spending limit and teardown time first. Use a restricted account and a private environment. This classroom server has no accounts or public access controls. Keep it on loopback and use the institution's approved remote access method. Review costs and remove temporary resources after the exercise.
