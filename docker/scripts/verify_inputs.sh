#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
no_args "$@"
need manifest.sha256 workload/elf.sha256 profile/self-train.yaml
sha256sum -c manifest.sha256 > "$out/inputs.log"
scripts/unpack_workload.sh >> "$out/inputs.log"
sha256sum -c workload/elf.sha256 >> "$out/inputs.log"
if [[ -d runtime ]]; then
  sha256sum -c runtime.sha256 >> "$out/inputs.log"
else
  (cd / && sha256sum -c /experiment/runtime-installed.sha256) >> "$out/inputs.log"
fi
tools/llvm-readelf -n workload/clang-original >> "$out/inputs.log"
tools/llvm-readelf -n workload/clang-debug >> "$out/inputs.log"
profile_id=$(awk '/binary-build-id:/ {print $2; exit}' profile/self-train.yaml)
tools/llvm-readelf -n workload/clang-original | grep -F "$profile_id" >> "$out/inputs.log"
echo PASS > "$out/inputs.status"
