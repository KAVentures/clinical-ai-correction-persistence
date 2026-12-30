#!/bin/bash
# Gate, frozen decision, then the main run. Each step resumes where it stopped.
cd "$(dirname "$0")"; export PYTHONPATH=src
collect() { for t in 1 2 3 4 5 6; do .venv/bin/python -m ccp.collect3 "$@" && return 0; echo "retry $t"; sleep 20; done; return 1; }
collect gate || exit 1
.venv/bin/python -m ccp.report3 gate || exit 1
git add results/gate && git commit -qm "Gate answers and decision" && git push -q origin main
.venv/bin/python -c "import json,sys; sys.exit(not json.load(open('results/gate/gate.json'))['pass'])" || { echo "STOPPED BY THE GATE"; exit 0; }
date; collect main || exit 1
date; echo "MAIN RUN COMPLETE"
