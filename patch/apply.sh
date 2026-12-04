#!/usr/bin/env bash
set -euo pipefail
patch_dir=$(cd "$(dirname "$0")" && pwd)
source_root=${1:?Usage: apply.sh /path/to/llvm-project-23.1.5.src}
revision=392dfff97d29b59d77e5cac6d4b6ef2585fe7117
if [ -e "$source_root/.git" ]; then
  actual=$(git -C "$source_root" rev-parse HEAD)
  [[ "$actual" == "$revision" ]] || { printf 'Expected %s, got %s\n' "$revision" "$actual" >&2; exit 1; }
fi
test -f "$source_root/llvm/CMakeLists.txt"
patch --dry-run --fuzz=0 -d "$source_root" -p1 < "$patch_dir/bolt-fragment-dwarf.patch"
patch --fuzz=0 -d "$source_root" -p1 < "$patch_dir/bolt-fragment-dwarf.patch"
