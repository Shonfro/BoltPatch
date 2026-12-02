#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
no_args "$@"
scripts/unpack_workload.sh
printf 'group\tverifier_exit\n' > "$out/dwarf-verifier.tsv"
for group in A-input B-stock C-patch-a; do
  elf="$out/$group.elf"
  [[ $group != A-input ]] || elf=workload/clang-debug
  need "$elf" tools/llvm-dwarfdump
  tools/llvm-dwarfdump --debug-info --show-form "$elf" > "$out/$group.debug-info"
  tools/llvm-readelf -SW "$elf" > "$out/$group.sections"
  tools/llvm-dwarfdump --debug-loclists --debug-rnglists --debug-line --eh-frame "$elf" > "$out/$group.sections-dwarf"
  code=0
  tools/llvm-dwarfdump --verify "$elf" > "$out/$group.verify" 2>&1 || code=$?
  printf '%s\t%s\n' "$group" "$code" >> "$out/dwarf-verifier.tsv"
  ((code<=1))
done
python3 scripts/analyze_locations.py dwarf
echo PASS > "$out/dwarf.status"
