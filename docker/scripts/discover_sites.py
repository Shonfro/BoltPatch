#!/usr/bin/env python3
"""Find actual machine instructions and symbols rather than historical output PCs."""
import re
import subprocess
import sys

if len(sys.argv) not in (2,3):
    raise SystemExit('usage: discover_sites.py ELF [ASM-OUTPUT]')
path=sys.argv[1]
code='_ZN5clang7CodeGen12CodeGenTypes24arrangeGlobalDeclarationENS_10GlobalDeclE'
parser='_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE'
names=[code,parser,parser+'.cold']
text=subprocess.check_output(['tools/llvm-objdump','-d','--disassemble-symbols='+','.join(names),path],text=True,stderr=subprocess.DEVNULL)
if len(sys.argv)==3:
    with open(sys.argv[2],'w') as out:
        out.write(text)
symbols={}
blocks={}
for line in text.splitlines():
    if m:=re.match(r'^([a-f0-9]+) <([^>]+)>:',line):
        if m[2] in names:
            symbols[m[2]]=int(m[1],16)
            name=m[2]
            blocks[name]=[]
        else:
            name=None
    elif line.startswith('Disassembly of section'):
        name=None
    elif 'name' in locals() and name and (m:=re.match(r'^\s*([a-f0-9]+): .*?\t(j\w+)\s+.*',line)):
        blocks[name].append((int(m[1],16),m[2],line))
def target(lines,needle):
    values=[pc for pc,_,line in lines if needle in line]
    if len(values)!=1:
        raise SystemExit(f'ambiguous {needle} in {path}: {values}')
    return values[0]
cold=parser+'.cold'
print(','.join(f'{n:x}' for n in (symbols[code],
      target(blocks[code],'arrangeCXXStructorDeclaration'),
      symbols[parser],target(blocks.get(cold,blocks[parser]),'Parser30ParseCXXPackIndexingExpression'),
      symbols.get(cold,0))))
