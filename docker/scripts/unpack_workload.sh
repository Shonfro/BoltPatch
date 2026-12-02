#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
[[ $# == 0 ]] || { echo 'Usage: unpack_workload.sh' >&2; exit 2; }
python3 - <<'PY'
import hashlib
import os
from pathlib import Path
import tempfile
import zlib

for line in Path("workload/elf.sha256").read_text().splitlines():
    expected, name = line.split("  ", 1)
    target = Path(name)
    if os.access(target, os.X_OK):
        continue
    decoder = zlib.decompressobj(wbits=31)
    digest = hashlib.sha256()
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            for part in sorted(target.parent.glob(target.name + ".gz.part-*")):
                with part.open("rb") as source:
                    while block := source.read(65536):
                        data = decoder.decompress(block)
                        output.write(data)
                        digest.update(data)
            data = decoder.flush()
            output.write(data)
            digest.update(data)
            if not decoder.eof or decoder.unused_data or digest.hexdigest() != expected:
                raise SystemExit(f"{target}: invalid gzip stream or SHA-256 mismatch")
            output.flush()
            temporary.chmod(0o755)
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
    print(f"{target}: OK")
PY
