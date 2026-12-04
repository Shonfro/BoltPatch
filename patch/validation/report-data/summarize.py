"""Recompute the report tables using the frozen evidence and ELF symbols."""
import csv
import gzip
import random
import re
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALIDATION = HERE.parent
PACKAGE = VALIDATION.parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(PACKAGE / 'docker/scripts'))
from dwarf_parser import address_ranges, parse


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def write(name, header, records):
    with (HERE / name).open('w') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(records)


with gzip.open(HERE / 'stock/stock-all-functions-emission-failure.log.gz', 'rt') as log:
    cfg = defaultdict(set)
    address = None
    for line in log:
        if line.startswith('Binary Function '):
            address = None
        if match := re.match(r'^  Address\s+: (0x[0-9a-f]+)', line):
            address = int(match[1], 16)
        if address is not None and (match := re.match(r'^  IsSimple\s+: ([01])', line)):
            cfg[address].add(match[1])

fragment_detail, fragment_summary = [], []
for program in ('zstd', 'sqlite'):
    candidates = rows(HERE / f'stock/{program}-fragments.tsv')
    counts = Counter()
    parents = set()
    for row in candidates:
        hot = row['input_hot']
        observed = cfg.get(int(hot, 16), set()) if program == 'sqlite' and hot else set()
        assert len(observed) <= 1, (program, row, observed)
        status = (next(iter(observed)) if observed and row['simple'] == 'unknown'
                  else row['simple'])
        counts[row['registered']] += 1
        counts[row['binding'], row['type']] += 1
        if hot not in parents:
            counts['stock', row['simple']] += 1
            counts['combined', status] += 1
            parents.add(hot)
        fragment_detail.append((program, row['fragment'], row['input_cold'], row['parent'], hot,
                                row['registered'], row['simple'], next(iter(observed), ''), status))
    assert all(row['input_hot'] for row in candidates)
    fragment_summary.append((program, len(candidates), counts['yes'], len(candidates)-counts['yes'],
                             counts['LOCAL', 'FUNC'], counts['LOCAL', 'NOTYPE'], len(parents),
                             *(counts[scope, state] for scope in ('stock', 'combined') for state in ('1', '0', 'unknown'))))
write('fragment-summary.tsv', 'program candidates registered rejected local_func local_notype unique_parents stock_simple stock_non_simple stock_unknown combined_simple combined_non_simple combined_unknown', fragment_summary)
write('fragment-parent-details.tsv', 'program fragment input_cold parent input_hot registered stock_simple sqlite_full_diagnostic_simple combined_simple', fragment_detail)


def covered(intervals, lo, hi):
    position = lo
    for start, end in sorted(intervals):
        if start > position:
            break
        position = max(position, end)
        if position >= hi:
            return True
    return False


def symbols(path):
    by_name = defaultdict(set)
    for line in subprocess.check_output(['readelf', '-Ws', path], text=True).splitlines():
        if match := re.match(r'^\s*\d+:\s+([0-9a-f]+)\s+(\d+)\s+\S+\s+\S+\s+\S+\s+(\d+)\s+(\S+)', line):
            addr, size, section, name = match.groups()
            if '.cold' in name and int(size):
                by_name[name].add((int(addr, 16), int(size), int(section)))
    return by_name


sqlite = VALIDATION / 'replay/sqlite'
original = list(parse(sqlite / 'input.dwarf.gz'))
selected = {row['fragment'] for row in rows(VALIDATION / 'selection/sqlite.tsv')}
candidates = rows(HERE / 'stock/sqlite-fragments.tsv')
assert len(selected) == len(selected & {row['fragment'] for row in candidates})
cu_records, cu_summaries, cu_entries = [], [], []
for mode in ('off', 'on'):
    output = list(parse(sqlite / f'{mode}.dwarf.gz'))
    assert len(original) == len(output)
    assert all(a['tag'] == b['tag'] for a, b in zip(original, output))
    by_origin = {a['oid']: b for a, b in zip(original, output)}
    elf = sqlite / f'{mode}.elf'
    syms = symbols(elf)
    section_lines = subprocess.check_output(['readelf', '-SW', elf], text=True)
    cold_sections = {int(m[0]): (int(m[1], 16), int(m[1], 16) + int(m[2], 16)) for m in
                     re.findall(r'\[\s*(\d+)\]\s+\.text\.cold\s+\S+\s+([0-9a-f]+)\s+[0-9a-f]+\s+([0-9a-f]+)', section_lines)}
    for die in output:
        if die['tag'] == 'compile_unit':
            for lo, hi in die['ranges']:
                if any(lo < end and start < hi for start, end in cold_sections.values()):
                    cu_entries.append((mode, die['oid'], hex(lo), hex(hi)))
    mode_details = []
    for row in candidates:
        name = row['fragment']
        subprogram = by_origin.get(row['input_die'])
        cu = subprogram['parents'][0] if subprogram else None
        options = syms[name]
        assert len(options) == 1, (name, options)
        start, size, section = next(iter(options))
        complete = covered(address_ranges(cu), start, start + size) if cu else False
        record = (mode, name, name in selected, section in cold_sections, hex(start), hex(start+size),
                  cu['oid'] if cu else '', complete)
        mode_details.append(record)
    cu_records.extend(mode_details)
    for scope, subset in [('all', mode_details), ('selected', [r for r in mode_details if r[2]]),
                          ('.text.cold', [r for r in mode_details if r[3]])]:
        cu_summaries.append((mode, scope, len(subset), sum(bool(r[6]) for r in subset),
                             sum(r[7] for r in subset), len({r[6] for r in subset if r[7]})))
write('sqlite-cu-fragments.tsv', 'mode fragment selected in_text_cold begin end output_cu fully_covered', cu_records)
write('sqlite-cu-summary.tsv', 'mode scope fragments cu_resolved fully_covered distinct_covering_cus', cu_summaries)
write('sqlite-cu-range-entries.tsv', 'mode output_cu begin end', cu_entries)

verifier = []
for program in ('zstd', 'sqlite', 'probe'):
    for mode in ('input', 'stock', 'off', 'on'):
        base = (HERE / f'stock/{program}' if mode == 'stock'
                else VALIDATION / f'replay/{program}/{mode}')
        status = base.with_suffix('.verify-exit').read_text().strip()
        counts = Counter()
        for line in base.with_suffix('.verify.log').read_text().splitlines():
            if not line.startswith('error: ') or re.search(r' occurred \d+ time\(s\)\.$', line):
                continue
            message = line[7:]
            if message == 'Aggregated error counts:':
                continue
            if message.startswith('.debug_str_offsets:'):
                counts['string_offset'] += 1
            elif message == 'DIE contains invalid DWARF expression:':
                counts['expression'] += 1
            elif message == "DIE address ranges are not contained in its parent's ranges:":
                counts['parent_range'] += 1
            else:
                raise ValueError(message)
        verifier.append((program, mode, status, sum(counts.values()), counts['string_offset'],
                         counts['expression'], counts['parent_range']))
write('verifier-summary.tsv', 'program mode exit diagnostics invalid_string_offset invalid_expression range_outside_parent', verifier)

samples = defaultdict(dict)
for row in rows(VALIDATION / 'timing-samples.tsv'):
    for metric in ('wall', 'child_cpu'):
        key = row['program'], row['phase'], metric
        samples[key][int(row['pair']), row['mode']] = float(row[f'{metric}_ms'])
randomizer = random.Random(51295903059)
pairs, timing = [], []
for key, group in samples.items():
    ids = sorted({index for index, _ in group})
    before, after = ([group[i, mode] for i in ids] for mode in ('off', 'on'))
    relative = [100 * (b / a - 1) for a, b in zip(before, after)]
    assert ids == list(range(1, 8))
    for i, a, b, pct in zip(ids, before, after, relative):
        pairs.append((*key, i, a, b, f'{pct:.3f}'))
    distribution = sorted(statistics.median(randomizer.choices(relative, k=len(relative))) for _ in range(20000))
    timing.append((*key, len(ids), *(f'{n:.3f}' for n in (statistics.median(before), statistics.median(after),
                 statistics.median(relative), distribution[499], distribution[19499]))))
write('timing-pairs.tsv', 'program phase metric pair off_ms on_ms on_minus_off_pct', pairs)
write('timing-ci.tsv', 'program phase metric pairs off_median_ms on_median_ms paired_median_pct ci95_lower_pct ci95_upper_pct', timing)
