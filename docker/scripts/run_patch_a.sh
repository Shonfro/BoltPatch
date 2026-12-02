#!/usr/bin/env bash
set -euo pipefail
[[ $# == 0 ]] || exit 2
exec "$(dirname "$0")/rewrite.sh" patch-a
