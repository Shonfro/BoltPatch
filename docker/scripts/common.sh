#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export LC_ALL=C
out=results
mkdir -p "$out"
need() { for file; do [[ -s "$file" ]] || { printf 'Missing input %s\n' "$file" >&2; return 2; }; done; }
no_args() { [[ $# == 0 ]] || { printf 'This command takes no arguments\n' >&2; return 2; }; }
summarize() { grep -E 'BOLT version|non-empty execution profile|SCTC: patched|pre-processing profile' "$1"; }
