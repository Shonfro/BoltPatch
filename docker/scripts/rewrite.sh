#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
[[ $# == 1 ]] || exit 2
case "$1" in
  stock) result=B-stock; extra=() ;;
  patch-a) result=C-patch-a; extra=(--debug-loclist-failclosed) ;;
  *) exit 2 ;;
esac
tool="bin/$1/llvm-bolt"
input=workload/clang-debug
scripts/unpack_workload.sh
profile=profile/self-train.yaml
need "$tool" "$input" "$profile"
args=("$tool" "$input" --data="$profile" -o "$out/$result.elf"
  --reorder-blocks=ext-tsp --reorder-functions=cdsort --split-functions
  --split-strategy=cdsplit --split-eh --indirect-call-promotion=calls
  --enable-bat --update-debug-sections --print-cache-metrics -v=1 "${extra[@]}")
printf '%q ' "${args[@]}" > "$out/$result.command"; printf '\n' >> "$out/$result.command"
if "${args[@]}" > "$out/$result.log" 2>&1; then
  need "$out/$result.elf"
  summarize "$out/$result.log" > "$out/$result.summary"
  grep -q 'SCTC: patched' "$out/$result.summary"
  sha256sum "$out/$result.elf" > "$out/$result.sha256"
  echo PASS > "$out/$result.status"
else
  code=$?
  printf 'FAIL %s\n' "$code" > "$out/$result.status"
  tail -35 "$out/$result.log" >&2
  exit "$code"
fi
