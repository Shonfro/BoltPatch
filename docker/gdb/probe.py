import gdb
import os

gdb.execute('set pagination off')
gdb.execute('set confirm off')
gdb.execute('set disable-randomization off')
gdb.execute('set debuginfod enabled off')
gdb.execute('starti')
binary = os.path.realpath(gdb.current_progspace().filename)
with open('/proc/%d/maps' % gdb.selected_inferior().pid) as maps:
    base, = [int(r.split()[0].split('-')[0],16) for r in maps
             if len(r.split(maxsplit=5)) == 6 and r.split()[2] == '00000000'
             and r.split(maxsplit=5)[-1].strip() == binary]
print('LOAD_BASE',hex(base))

def registers():
    return tuple(int(gdb.parse_and_eval('$'+r)) for r in ('rdi','rsi'))

class Entry(gdb.Breakpoint):
    values = None
    def stop(self):
        self.values = registers()
        return False

class Probe(gdb.Breakpoint):
    hits = 0
    def __init__(self, site, address, entry, variables, taken):
        super().__init__('*%#x' % (base+address),internal=True)
        self.site,self.address,self.entry,self.variables,self.taken = site,address,entry,variables,taken
    def stop(self):
        zf = (int(gdb.parse_and_eval('$eflags')) >> 6) & 1
        if self.taken and not zf:
            return False
        self.hits += 1
        current = registers()
        assert self.entry.values == current, (self.site,self.entry.values,current)
        print('OBS',self.site,hex(self.address),'RDI',hex(current[0]),'RSI',hex(current[1]),'ZF',zf)
        for command in ('x/i $pc','info scope *$pc','info args','info locals','info frame','info registers rdi rsi eflags','bt 4'):
            print(command,gdb.execute(command,to_string=True).strip(),sep='\n')
        for variable,index in self.variables:
            value = '(unsigned long)this' if index == 0 else '(unsigned long)PackIdExpression.Value'
            try:
                observed = int(gdb.parse_and_eval(value))
                print('VALUE',self.site,variable,hex(observed),'MATCH' if observed==current[index] else 'MISMATCH')
            except gdb.error as exc:
                print('VALUE',self.site,variable,'UNAVAILABLE',str(exc))
            for form in (variable,variable+'@entry'):
                try:
                    print('print '+form,gdb.execute('print '+form,to_string=True).strip(),sep='\n')
                except gdb.error as exc:
                    print('print '+form,str(exc),sep='\n')
        frame=gdb.newest_frame()
        caller=frame.older()
        if caller is not None:
            caller.select()
            print('CALLER',caller.name(),hex(caller.pc()))
            print(gdb.execute('info args',to_string=True).strip())
            frame.select()
        self.enabled=False
        return False

sites=os.environ['ANCHOR_SITES']
a,b,c,d,cold=tuple(int(x,16) for x in sites.split(','))
code=Entry('*%#x' % (base+a),internal=True)
parser=Entry('*%#x' % (base+c),internal=True)
code_vars=[('this',0)]
parser_vars=[('this',0),('PackIdExpression',1)]
probes=[Probe('CodeGen-hot',a+0x10,code,code_vars,False),
        Probe('CodeGen-tail',b,code,code_vars,True),
        Probe('Parser-hot',c+3,parser,parser_vars,False),
        Probe('Parser-tail',d,parser,parser_vars,True)]
if cold:
    probes.append(Probe('Parser-cold-entry',cold,parser,parser_vars,False))
gdb.execute('continue')
for probe in probes:
    print('HITS',probe.site,probe.hits)
assert all(p.hits==1 for p in probes)
