"""Run fixed cold PCs in all three frozen workloads against raw registers."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from rewrite import ROOT

results = Path(sys.argv[1]).resolve()
sites = [
    ('zstd','compress','srcSize',0x8601e,0x4035da,'rsi',9282866),
    ('zstd','decompress','alreadyDecoded',0x9935b,0x405b98,'r12',0),
    ('sqlite','blob','iRow',0xaaef9,0x409880,'r15',1),
    ('sqlite','fts5','nToken',0x132523,0x408e00,'rcx',9),
    ('probe','pre_call','value',0x1183,0x400147,'rdi',0),
    ('probe','entry_value','value',0x1188,0x40014c,'rdi',None),
]
commands = """set pagination off
set confirm off
set debuginfod enabled off
set disable-randomization off
{start}
python
import json
from pathlib import Path
import gdb
binary = str(Path(gdb.current_progspace().filename).resolve())
maps = gdb.execute('info proc mappings', to_string=True)
for line in maps.splitlines():
    fields = line.split()
    if len(fields) >= 5 and fields[0].startswith('0x') and int(fields[3],16)==0 and fields[-1]==binary:
        base = int(fields[0],16)
        break
else:
    raise RuntimeError('missing executable mapping')
pc = base + {va}
gdb.execute(f'tbreak *{{pc:#x}}')
gdb.execute('continue')
assert int(gdb.parse_and_eval('$pc')) == pc
raw = int(gdb.parse_and_eval('${register}')) & ((1 << 64)-1)
try:
    var = gdb.parse_and_eval('{variable}')
    display = str(var)
    value = None if var.is_optimized_out else int(var)
except gdb.error as exc:
    value = None
    display = str(exc)
print('RESULT ' + json.dumps(dict(value=value, register=raw, display=display)))
end
"""
with (results/'gdb.tsv').open('w') as stream:
    writer = csv.writer(stream,delimiter='\t',lineterminator='\n')
    writer.writerow(('program','site','mode','variable','elf_va','gdb','register','raw_value'))
    for case,site,var,in_pc,out_pc,reg,expected in sites:
        fixture = ROOT/'workload'/case
        for mode in ('input','off','on'):
            elf = fixture/'input.elf' if mode=='input' else results/case/f'{mode}.elf'
            va = in_pc if mode=='input' else out_pc
            with tempfile.TemporaryDirectory(dir=results) as folder:
                folder = Path(folder)
                start = 'starti'
                if case == 'sqlite':
                    args = ['-batch','-bail','-cmd','.parameter set :n_orders 200000',folder/'orders.db']
                    start += f' < {fixture/"workload.sql"}'
                elif case == 'probe':
                    args = ['error-path']
                elif site == 'compress':
                    args = ['-q','-f','-T1','-3',fixture/'sqlite3.c','-o','/dev/null']
                else:
                    args = ['-q','-t',fixture/'host-perf.elf.3.zst']
                script = folder/'test.gdb'
                script.write_text(commands.format(start=start,va=va,register=reg,variable=var))
                log = results/case/f'gdb-{site}-{mode}.log'
                with log.open('wb') as file:
                    subprocess.run(['gdb','-q','-nx','-batch','-x',script,'--args',elf,*args],
                                   stdout=file,stderr=subprocess.STDOUT,check=True)
                line, = [ln for ln in log.read_text().splitlines() if ln.startswith('RESULT ')]
                row = json.loads(line.removeprefix('RESULT '))
                if expected is not None:
                    assert row['register'] == expected
                    assert row['value'] == (None if mode=='off' else expected), (case,site,mode,row)
                writer.writerow((case,site,mode,var,hex(va),row['display'],reg,row['register']))
