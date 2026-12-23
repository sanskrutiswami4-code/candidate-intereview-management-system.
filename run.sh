#!/bin/sh
# Launch the numbered menu from any folder on Linux or WSL.
set -eu
cd "$(dirname "$0")/.."
umask 077
exec python3 app.py --cli "$@"
