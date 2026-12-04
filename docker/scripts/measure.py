"""Alternate OFF/ON pairs on a fixed CPU and report wall and child CPU time."""
import csv
import os
from pathlib import Path
import resource
import statistics
import subprocess
import sys
import tempfile
import time

from rewrite import CASES, ROOT, rewrite

work = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
pairs = int(sys.argv[3]) if len(sys.argv) > 3 else 7
assert pairs >= 3
cpu = int(os.environ.get('BOLT_BENCH_CPU', sorted(os.sched_getaffinity(0))[-1]))
os.sched_setaffinity(0, {cpu})
out.mkdir(parents=True, exist_ok=True)
(out/'timing-environment.txt').write_text(f'cpu={cpu}\npairs={pairs}\nwarmup_pairs=1\n'
                                        f'kernel={os.uname().release}\n'
                                        'rewrite=without verbose diagnostics\n')


def call(args, stdin=None):
    subprocess.run(args, stdin=stdin, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, check=True)


def measure(operation):
    prev = resource.getrusage(resource.RUSAGE_CHILDREN)
    start = time.perf_counter()
    operation()
    elapsed = time.perf_counter() - start
    end = resource.getrusage(resource.RUSAGE_CHILDREN)
    return elapsed, (end.ru_utime - prev.ru_utime) + (end.ru_stime - prev.ru_stime)


def run_app(case, mode, tmp):
    binary = work/case/f'{mode}.elf'
    fixture = ROOT/'workload'/case
    if case == 'zstd':
        archive = tmp/'data.zst'
        call([binary, '-q', '-f', '-T1', '-3', fixture/'sqlite3.c', '-o', archive])
        call([binary, '-q', '-t', archive])
    elif case == 'sqlite':
        with (fixture/'workload.sql').open('rb') as script:
            call([binary, '-batch', '-bail', '-cmd', '.parameter set :n_orders 160000',
                  tmp/'orders.db'], stdin=script)
    else:
        for _ in range(20):
            call([binary])
            call([binary, 'error-path'])


samples = {}
with (out/'timing-samples.tsv').open('w') as stream:
    writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
    writer.writerow(('program','phase','pair','mode','wall_ms','child_cpu_ms'))
    for case in CASES:
        for phase in ('rewrite','application'):
            for i in range(pairs+1):
                for mode in (('off','on') if i % 2 == 0 else ('on','off')):
                    with tempfile.TemporaryDirectory(dir=out) as folder:
                        tmp = Path(folder)
                        if phase == 'rewrite':
                            result = measure(lambda: call(rewrite(case, mode, tmp/'result.elf')))
                        else:
                            result = measure(lambda: run_app(case, mode, tmp))
                    if i:
                        ms = tuple(1000*v for v in result)
                        samples[case,phase,mode,i] = ms
                        writer.writerow((case,phase,i,mode,*(f'{v:.3f}' for v in ms)))
                        stream.flush()
            print(case, phase, 'measured', flush=True)

with (out/'timing-summary.tsv').open('w') as stream:
    writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
    writer.writerow(('program','phase','metric','off_median_ms','on_median_ms',
                     'paired_median_on_minus_off_pct','paired_min_pct','paired_max_pct'))
    for case in CASES:
        for phase in ('rewrite','application'):
            for j, metric in enumerate(('wall','child_cpu')):
                off, on = ([samples[case,phase,mode,i][j] for i in range(1,pairs+1)]
                           for mode in ('off','on'))
                relative = [100*(b/a - 1) for a,b in zip(off,on)]
                writer.writerow((case,phase,metric,*(f'{v:.3f}' for v in
                                (statistics.median(off), statistics.median(on),
                                 statistics.median(relative), min(relative),max(relative)))))
