#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
out=${1:-results}
python3 scripts/run_all.py "$out"
python3 scripts/accept.py "$out"
