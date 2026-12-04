"""Rewrite all frozen inputs, capture DWARF, and run application smoke tests."""
import gzip
import hashlib
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from rewrite import CASES, ROOT, rewrite

out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'results').resolve()
out.mkdir(parents=True, exist_ok=True)
dumper = ROOT / 'tools/llvm-dwarfdump'
mode_names = ('input', 'off', 'on')


def run(args, **options):
    return subprocess.run(args, check=True, **options)


def smoke(case, mode, elf, target):
    fixture = ROOT / 'workload' / case
    if case == 'probe':
        run([elf])
        run([elf, 'error-path'])
    elif case == 'zstd':
        packed = target / f'{mode}.zst'
        run([elf, '-q', '-f', '-T1', '-3', fixture/'sqlite3.c', '-o', packed])
        with (target / f'{mode}.out').open('wb') as output:
            run([elf, '-q', '-dc', packed], stdout=output)
        assert (target / f'{mode}.out').read_bytes() == (fixture/'sqlite3.c').read_bytes()
    else:
        with (fixture/'workload.sql').open('rb') as sql, (target/f'{mode}.sql.txt').open('wb') as log:
            db = target/f'{mode}.db'
            if db.exists():
                raise FileExistsError(f'Use a fresh result directory: {db}')
            run([elf, '-batch', '-bail', '-cmd', '.parameter set :n_orders 200000', db],
                stdin=sql, stdout=log)
        assert (target/f'{mode}.sql.txt').read_text().splitlines()[-1] == 'ok'


manifest = []
for case in CASES:
    target = out / case
    target.mkdir(exist_ok=True)
    fixture = ROOT / 'workload' / case
    for mode in mode_names:
        elf = fixture/'input.elf' if mode == 'input' else target/f'{mode}.elf'
        if mode != 'input':
            replay = target/'rewrite.elf'
            args = rewrite(case, mode, replay, diagnostic=True)
            (target/f'{mode}.command').write_text(shlex.join(args)+'\n')
            with (target/f'{mode}.log').open('wb') as log:
                run(args, stdout=log, stderr=subprocess.STDOUT)
            replay.replace(elf)
        manifest.append((hashlib.sha256(elf.read_bytes()).hexdigest(), elf))
        with gzip.open(target/f'{mode}.dwarf.gz', 'wb') as archive:
            data = subprocess.check_output([dumper, '-v', '--debug-info', elf])
            archive.write(data)
        with (target/f'{mode}.verify.log').open('wb') as log:
            rc = subprocess.run([dumper, '--verify', elf], stdout=log,
                                stderr=subprocess.STDOUT).returncode
        (target/f'{mode}.verify-exit').write_text(f'{rc}\n')
        smoke(case, mode, elf, target)
    if case == 'sqlite':
        reference = (target/'input.sql.txt').read_bytes()
        assert all((target/f'{mode}.sql.txt').read_bytes() == reference for mode in ('off','on'))
    print(case, 'rewrite and smoke passed', flush=True)
(out/'outputs.sha256').write_text(''.join(f'{digest}  {os.path.relpath(path, out)}\n' for digest,path in manifest))
