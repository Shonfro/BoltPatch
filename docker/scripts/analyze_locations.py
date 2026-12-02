#!/usr/bin/env python3
"""Archive the three target lists and classify actual GDB observations."""
import csv
from pathlib import Path
import re
import sys
import subprocess

groups=('A-input','B-stock','C-patch-a')
out=Path('results')
if len(sys.argv)!=2 or sys.argv[1] not in ('dwarf','gdb'):
    raise SystemExit('usage: analyze_locations.py dwarf|gdb')
mode=sys.argv[1]

def write(path,header,rows):
    with path.open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def list_bytes(data, off):
    def leb():
        nonlocal off
        value = 0
        shift = 0
        while True:
            byte = data[off]
            off += 1
            value |= (byte&127)<<shift
            if not byte&128:
                return value
            shift+=7
    while data[off]:
        kind = data[off]
        off += 1
        if kind == 1:
            leb()
            continue
        if kind == 6:
            off += 8
            continue
        if kind in (2,3,4):
            leb()
            leb()
        elif kind == 7:
            off += 16
        elif kind == 8:
            off += 8
            leb()
        else:
            assert kind == 5, kind
        length=leb()
        yield data[off:off+length].hex(' ') or '<empty>'
        off+=length

def dwarf():
    rows=[]
    entries_raw=[]
    fn_names={'arrangeGlobalDeclaration':'CodeGen','tryParseCXXPackIndexingExpression':'Parser'}
    for group in groups:
        elf=Path('workload/clang-debug') if group=='A-input' else out/f'{group}.elf'
        sections=subprocess.check_output(['tools/llvm-readelf','-SW',elf],text=True)
        m=re.search(r'\.debug_loclists\s+PROGBITS\s+[0-9a-f]+\s+([0-9a-f]+)\s+([0-9a-f]+)',sections)
        offset,size=(int(n,16) for n in m.groups())
        with elf.open('rb') as f:
            f.seek(offset)
            loclists=f.read(size)
        fn=None
        pending=None
        block=[]
        physical=None
        def capture():
            nonlocal fn,physical
            if not pending:
                return
            offset,depth,tag=pending
            text='\n'.join(block)
            if tag=='subprogram':
                fn=None
                if 'DW_AT_low_pc' in text or 'DW_AT_ranges' in text:
                    fn=next((value for key,value in fn_names.items() if key in text),None)
                physical=(offset,' | '.join(line.strip() for line in block if 'DW_AT_' in line or '[' in line))
            if tag!='formal_parameter' or not fn:
                return
            m=re.search(r'DW_AT_(?:abstract_origin|name).*?"(this|PackIdExpression)"',text)
            if not m or depth!=5:
                return
            entries=[(a,b,e.rstrip()) for a,b,e in re.findall(r'\[(0x[0-9a-f]+), (0x[0-9a-f]+)\): (.*)',text) if int(a,16)<int(b,16)]
            variable=m[1]
            list_offset=re.search(r'loclist = (0x[0-9a-f]+)',text)
            all_entries=re.findall(r'\[(0x[0-9a-f]+), (0x[0-9a-f]+)\): (.*)',text)
            if list_offset:
                encoding=list(list_bytes(loclists,int(list_offset[1],16)))
                assert len(all_entries)==len(encoding),(group,fn,variable,all_entries,encoding)
                for (a,b,e),code in zip(all_entries,encoding):
                    entries_raw.append([group,fn,variable,physical[0],offset,a,b,e,code,int(a,16)<int(b,16)])
            rows.append([group,fn,variable,physical[0],offset,physical[1],len(entries),
                         ' | '.join(f'[{a},{b}):{e}' for a,b,e in entries)])
        with (out/f'{group}.debug-info').open() as f:
            for line in f:
                if m:=re.match(r'^(0x[0-9a-f]+):( +)(?:DW_TAG_(\w+)|(NULL))',line):
                    capture()
                    pending=(m[1],len(m[2]),m[3] or 'NULL')
                    block=[]
                elif pending:
                    block.append(line)
        capture()
    write(out/'target-location-lists.tsv','group function variable physical_die variable_die physical_metadata nonempty_entries range_expressions',rows)
    write(out/'target-location-entries.tsv','group function variable physical_die variable_die begin end expression bytes nonempty',entries_raw)
    for group in groups:
        hits=[r for r in rows if r[0]==group]
        if len(hits)!=3:
            raise SystemExit(f'{group}: expected 3 physical parameter DIEs, got {len(hits)}')

def gdb():
    rows=[]
    lists=list(csv.DictReader((out/'target-location-lists.tsv').open(),delimiter='\t'))
    for group in groups:
        text=(out/'gdb'/f'{group}.log').read_text()
        if 'exited normally' not in text:
            raise SystemExit(f'{group} GDB process failed')
        for part in re.split(r'(?=^OBS )',text,flags=re.M)[1:]:
            site,pc,rdi,rsi,zf=re.match(r'OBS (\S+) (0x\w+) RDI (0x\w+) RSI (0x\w+) ZF (\d+)',part).groups()
            for var,value in re.findall(r'^VALUE \S+ (\S+) (.*)$',part,re.M):
                reason=re.search(r'^print '+var+r'@entry\n([^\n]+)',part,re.M)
                reason=reason[1] if reason else ''
                lst,=[item for item in lists if item['group']==group and item['function']==site.split('-')[0] and item['variable']==var]
                contains=any(int(a,16)<=int(pc,16)<int(b,16) for a,b in re.findall(r'\[(0x[0-9a-f]+),(0x[0-9a-f]+)\)',lst['range_expressions']))
                status=('CORRECT' if value.endswith(' MATCH') else
                        'SEMANTIC_INVALID' if value.endswith(' MISMATCH') else
                        'LOCATION_MISSING' if not contains else
                        'EXTERNAL_BLOCKED' if 'cannot find DW_TAG_call_site' in reason or 'DW_AT_call_target' in reason else 'UNVERIFIED')
                rows.append([group,site,var,pc,rdi,rsi,zf,int(contains),status,value,reason])
    write(out/'gdb-summary.tsv','group site variable pc RDI RSI ZF list_at_pc classification value diagnostic',rows)
    statuses=('CORRECT','LOCATION_MISSING','EXTERNAL_BLOCKED','SEMANTIC_INVALID','UNVERIFIED')
    write(out/'gdb-counts.tsv','group '+' '.join(statuses),
          [[group,*[sum(r[0]==group and r[8]==stat for r in rows) for stat in statuses]] for group in groups])
    if any(r[8]=='SEMANTIC_INVALID' for r in rows):
        raise SystemExit('wrong GDB value')

(dwarf if mode=='dwarf' else gdb)()
