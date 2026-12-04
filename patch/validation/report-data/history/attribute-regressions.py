"""Join regressed cold contributions to per-entry ON diagnostics."""
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

evidence = Path('evidence')
start = re.compile(r'P0-A CU=(0x[0-9a-f]+) DIE=(0x[0-9a-f]+) input=\[(0x[0-9a-f]+), (0x[0-9a-f]+)\)')
terminal = re.compile(r'\brejected=(\w+) output=none|\boutput=\[(0x[0-9a-f]+), (0x[0-9a-f]+)\)')
field = re.compile(r'\b(anchor-status|owner|physical|emitted|folded|expr|context/anchor)=([^\s]+)')
records = defaultdict(list)
log = (evidence / 'on.log').read_text()
headers = list(start.finditer(log))
for i, match in enumerate(headers):
    cu, die, lo, hi = (int(v, 16) for v in match.groups())
    end = headers[i + 1].start() if i + 1 < len(headers) else len(log)
    body = log[match.end():end].splitlines()[0]
    parsed = terminal.findall(body)
    records[die].append(dict(cu=cu, low=lo, high=hi,
                             reasons=sorted({reason for reason, _, _ in parsed if reason}),
                             output=sorted({(a,b) for _, a, b in parsed if a}),
                             **dict(field.findall(body))))
with (evidence / 'location-diff.tsv').open() as file:
    bad = [row for row in csv.DictReader(file, delimiter='\t') if row['status'] == 'regressed']
assert len(bad) == 229
summary = Counter()
expression_types = Counter()
with (evidence / 'regression-attribution.tsv').open('w') as file:
    writer = csv.writer(file, delimiter='\t', lineterminator='\n')
    writer.writerow([*bad[0], 'source_input', 'trace_cu', 'reason', 'expr_bytes',
                     'owner', 'emitted', 'diagnostic_ranges'])
    for row in bad:
        die, begin, end = (int(row[key], 16) for key in ('input_die','input_begin','input_end'))
        matches = [entry for entry in records[die] if entry['low'] <= begin < end <= entry['high']]
        exact = [entry for entry in matches if (entry['low'], entry['high']) == (begin, end)]
        if exact:
            matches = exact
        if not matches:
            summary['NO_JOIN'] += 1
            writer.writerow([*row.values(), '', '', 'NO_JOIN'])
            continue
        assert len(matches) == 1, (row, matches)
        match, = matches
        reason = '+'.join(match['reasons']) or ('TRANSLATED' if match['output'] else 'NO_TERMINAL')
        summary[reason] += 1
        expression_types[reason, '+'.join(re.findall(r'DW_OP_\w+', row['expr'])) or '<unparsed>'] += 1
        writer.writerow([*row.values(), f"{match['low']:#x}..{match['high']:#x}",
                         f"{match['cu']:#x}", reason, match.get('expr',''),
                         match.get('owner',''), match.get('emitted',''),
                         ','.join(f'{a}..{b}' for a,b in match['output'])])
for reason, count in summary.most_common():
    print(f'{reason}\t{count}')
print()
for (reason, expression), count in expression_types.most_common():
    print(f'{reason}\t{expression}\t{count}')
