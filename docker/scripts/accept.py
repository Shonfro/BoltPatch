"""Check ranges, location preservation, and frozen executable/BAT fingerprints."""
from collections import Counter
import csv
import gzip
import hashlib
from pathlib import Path
import re
import subprocess
import sys

from dwarf_parser import address_ranges, attribute, parse
from rewrite import CASES, ROOT


def sections(elf):
    header = subprocess.check_output(['readelf', '-SW', elf], text=True)
    result = {}
    for line in header.splitlines():
        match = re.match(r'^\s*\[\s*\d+\]\s+(\S+)\s+\S+\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)\s+[0-9a-f]+\s+(\S+)', line)
        if match:
            name, va, offset, size, flags = match.groups()
            if 'X' in flags or name in ('.note.bolt_bat','.debug_addr'):
                result[name] = int(va,16), int(offset,16), int(size,16)
    with elf.open('rb') as data:
        for name, (va,offset,size) in result.items():
            data.seek(offset)
            result[name] = va, data.read(size)
    return result


def canonical(expr, die, addr_data, ids):
    expr = re.sub(r'\(0x[0-9a-f]+ -> (0x[0-9a-f]+)\)',
                  lambda m: f'(DIE {ids.get(int(m[1],16),m[1])})', expr)
    if 'DW_OP_addrx' not in expr:
        return expr
    base = int(re.search(r'0x[0-9a-f]+',attribute(die['parents'][0],'addr_base'))[0],16)

    def address(match):
        start = base + int(match[1],16)*8
        assert start+8 <= len(addr_data)
        return f'DW_OP_addr {int.from_bytes(addr_data[start:start+8],"little"):#x}'

    return re.sub(r'DW_OP_addrx (0x[0-9a-f]+)', address, expr)


def gaps(entries, lo, hi):
    position = lo
    for a,b in sorted((max(lo,a),min(hi,b)) for a,b in entries if a < hi and lo < b):
        if position < a:
            yield position,a
        position = max(position,b)
    if position < hi:
        yield position,hi


def check(case, target):
    fixture = ROOT/'workload'/case
    before, after = (sections(target/f'{mode}.elf') for mode in ('off','on'))
    before_addr = before.pop('.debug_addr',(0,b''))[1]
    after_addr = after.pop('.debug_addr',(0,b''))[1]
    assert before == after and '.note.bolt_bat' in before
    frozen = (fixture/'machine.tsv').read_text().splitlines()
    assert sorted(frozen) == sorted(f'{name}\t{va:#x}\t{hashlib.sha256(data).hexdigest()}'
                                    for name,(va,data) in before.items())
    src, off, on = (list(parse(target/f'{mode}.dwarf.gz')) for mode in ('input','off','on'))
    assert len(src) == len(off) == len(on)
    ida = {int(a['oid'],16): s['oid'] for s,a in zip(src,off)}
    idb = {int(b['oid'],16): s['oid'] for s,b in zip(src,on)}
    source_index = {}
    counts = Counter()
    for s,a,b in zip(src,off,on):
        assert s['tag'] == a['tag'] == b['tag']
        source_index[s['oid']] = (a,b)
        aa = address_ranges(a)
        if s['tag'] in ('compile_unit','subprogram'):
            br = address_ranges(b)
            assert all(not list(gaps(br,lo,hi)) for lo,hi in aa), (case,s['oid'])
            if not all(not list(gaps(aa,lo,hi)) for lo,hi in br):
                counts[s['tag']] += 1
        ea,eb = (node['attrs'].get('location',('','')) for node in (a,b))
        if 'DW_FORM_exprloc' in (ea[0],eb[0]):
            assert ea[0] == eb[0]
            assert canonical(ea[1],a,before_addr,ida) == canonical(eb[1],b,after_addr,idb)
        by_expr = {}
        for lo,hi,expr in b['locations']:
            by_expr.setdefault(canonical(expr,b,after_addr,idb),[]).append((lo,hi))
        for lo,hi,expr in a['locations']:
            assert not list(gaps(by_expr.get(canonical(expr,a,before_addr,ida),()),lo,hi)), (case,s['oid'],hex(lo))
    with gzip.open(fixture/'cold-contributions.tsv.gz','rt') as stream:
        for row in csv.DictReader(stream,delimiter='\t'):
            if not row['output_expected']:
                counts['unmapped'] += 1
                continue
            lo,hi = [int(x,16) for x in row['output_expected'].split('..')]
            a,b = source_index[row['input_die']]
            for mode,die in [('off',a),('on',b)]:
                missed = list(gaps([(lo,hi) for lo,hi,_ in die['locations']],lo,hi))
                counts[mode+'_missing'] += bool(missed)
            counts['mapped'] += 1
    return counts


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    columns = ['mapped','unmapped','off_missing','on_missing','subprogram','compile_unit']
    with (out/'acceptance.tsv').open('w') as stream:
        writer = csv.writer(stream,delimiter='\t',lineterminator='\n')
        writer.writerow(['case',*columns,'off_existing_coverage_lost','machine_equal','bat_equal'])
        for item in CASES:
            counts = check(item,out/item)
            writer.writerow([item,*(counts[k] for k in columns),0,True,True])
            print(item, dict(counts), flush=True)
