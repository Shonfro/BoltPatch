#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
no_args "$@"
dir="$out/regression"
mkdir -p "$dir"
printf 'variant\tfixture\tverifier\texpected_signal\n' > "$dir/status.tsv"
variant=patch-a
for test in route-b foreign foreign-first; do
  input="workload/regression/$test.elf"
  need "$input" "bin/$variant/llvm-bolt"
  key="$dir/$variant-$test"
  cmd=("bin/$variant/llvm-bolt" "$input" -o "$key.elf" --update-debug-sections --debug-loclist-failclosed --enable-bat --print-cache-metrics -v=1)
  printf '%q ' "${cmd[@]}" > "$key.command"
  "${cmd[@]}" > "$key.log" 2>&1
  tools/llvm-dwarfdump --verify "$key.elf" > "$key.verify" 2>&1
  case "$test" in
    foreign|foreign-first)
      signal=FOREIGN_FAMILY
      grep -q "rejected=$signal" "$key.log";;
    route-b)
      signal=verified-fragment
      grep -Eq 'owner=.*cold.* output=\[' "$key.log"
      grep -q 'rejected=UNVERIFIED_MAPPING' "$key.log";;
  esac
  printf '%s\t%s\tPASS\t%s\n' "$variant" "$test" "$signal" >> "$dir/status.tsv"
done
echo PASS > "$out/regression.status"
