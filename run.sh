#!/bin/sh
project=$(CDPATH= cd "$(dirname "$0")" && pwd) || exit 1
export PYTHONPATH="$project/src"
if [ -x "$project/.venv/bin/python" ]; then
    exec "$project/.venv/bin/python" -m config30 "$@"
fi
exec python3 -m config30 "$@"
