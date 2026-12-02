#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
no_args "$@"
trap 'code=$?; printf "FAIL %s\n" "$code" > "$out/run-all.status"; scripts/generate_manifest.sh results || true; exit "$code"' ERR
for step in verify_environment verify_inputs run_stock run_patch_a compare_dwarf run_gdb_tests run_regression; do
  printf 'Running %s\n' "$step" | tee -a "$out/run-all.log"
  "scripts/$step.sh"
done
echo PASS > "$out/run-all.status"
scripts/generate_manifest.sh results
