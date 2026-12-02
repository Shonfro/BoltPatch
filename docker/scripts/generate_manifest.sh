#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
[[ $# == 1 ]] || { echo 'Usage: generate_manifest.sh inputs|results' >&2; exit 2; }
case "$1" in
 inputs) dest=manifest.sha256; dirs=(bin tools workload profile gdb scripts expected) ;;
 results) dest="$out/manifest.sha256"; dirs=("$out") ;;
 *) exit 2 ;;
esac
find "${dirs[@]}" -type f ! -name manifest.sha256 ! -path 'workload/clang-original' ! -path 'workload/clang-debug' ! -path 'results/p0-a14/*' -print0 | sort -z | xargs -0r sha256sum > "$dest"
if [[ $1 == inputs ]]; then
  find runtime -type f -print0 | sort -z | xargs -0r sha256sum > runtime.sha256
  sed 's@  runtime/@  @' runtime.sha256 > runtime-installed.sha256
fi
test -s "$dest"
printf 'Wrote %s\n' "$dest"
