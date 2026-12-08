#!/usr/bin/env sh
# Rebuild every table and figure of the replication package.
# Usage:  sh run_all.sh
set -eu
cd "$(dirname "$0")"

python3 -m pip install -r requirements.txt
if [ -z "${RSCRIPT:-}" ]; then
  if command -v Rscript >/dev/null 2>&1; then
    RSCRIPT=$(command -v Rscript)
    export RSCRIPT
  else
    echo "warning: Rscript not on PATH; export RSCRIPT=/path/to/Rscript for the figures" >&2
  fi
fi

python3 reproduce.py all
echo
echo "Verifying that every artefact reproduces ..."
python3 verify_outputs.py
