"""Shared argument construction for acceptance runs and timing."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ('zstd', 'sqlite', 'probe')


def rewrite(case, mode, output, diagnostic=False):
    fixture = ROOT / 'workload' / case
    args = [str(ROOT / 'bin/llvm-bolt'), str(fixture / 'input.elf'),
            '-o', str(output), '--relocs', '--update-debug-sections', '--enable-bat',
            '--reorder-functions=none', '--reorder-blocks=none',
            f'--enable-fragment-aware-dwarf-recovery={str(mode == "on").lower()}']
    if case != 'probe':
        args += ['--lite=false', '--data=' + str(fixture / 'bolt.yaml'),
                 '--funcs-file=' + str(fixture / 'selected.regex')]
    if diagnostic:
        args += ['-v=1', '--debug-loclist-failclosed']
    return args
