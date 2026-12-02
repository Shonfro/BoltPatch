#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
no_args "$@"
{
  uname -m
  gdb --version | sed -n '1p'
  python3 --version
  for kind in stock patch-a; do
    need "bin/$kind/llvm-bolt" "bin/$kind/perf2bolt"
    version=$(bin/"$kind"/llvm-bolt --version)
    grep -Eq 'LLVM version 23\.1\.5([[:space:]]|$)' <<< "$version"
    printf '%s\n%s\n' "$kind" "$version"
    ldd "bin/$kind/llvm-bolt"
  done
  for tool in llvm-dwarfdump llvm-objdump llvm-readelf; do "tools/$tool" --version; done
} > "$out/environment.log"
if grep -q 'not found' "$out/environment.log"; then exit 1; fi
echo PASS > "$out/environment.status"
