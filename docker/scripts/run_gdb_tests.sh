#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
no_args "$@"
scripts/unpack_workload.sh
mkdir -p "$out/gdb"
for group in A-input B-stock C-patch-a; do
  elf="$out/$group.elf"
  [[ "$group" != A-input ]] || elf=workload/clang-debug
  need "$elf" workload/probe.cpp gdb/probe.py
  sites=$(python3 scripts/discover_sites.py "$elf" "$out/gdb/$group.asm")
  printf '%s\n' "$sites" > "$out/gdb/$group.sites"
  ANCHOR_SITES="$sites" gdb -nx -batch -ex 'source gdb/probe.py' --args "$elf" \
    -cc1 -std=c++2c -emit-obj -o /dev/null workload/probe.cpp > "$out/gdb/$group.log" 2>&1
  grep -q 'HITS Parser-tail 1' "$out/gdb/$group.log"
  ! grep -q '^VALUE .*MISMATCH' "$out/gdb/$group.log" || exit 1
done
python3 scripts/analyze_locations.py gdb
