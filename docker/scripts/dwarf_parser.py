import gzip
import re

die_pattern = re.compile(r'^(0x[0-9a-f]+):( +)(DW_TAG_\w+|NULL)\b')
attr_pattern = re.compile(r'^\s+DW_AT_(\w+) \[(DW_FORM_\w+)\]\s*\((.*)')
ranges_pattern = re.compile(r'\[(0x[0-9a-f]+), (0x[0-9a-f]+)\)(?:: (.*))?')

def parse(path):
    parents = []
    current = None
    with gzip.open(path, 'rt') as source:
        for line in source:
            if match := die_pattern.match(line):
                if current:
                    yield current
                    current = None
                oid, spaces, tag = match.groups()
                depth = (len(spaces)-1)//2
                parents = parents[:depth]
                if tag != 'NULL':
                    current = dict(oid=oid, tag=tag[7:], attrs={}, ranges=[], locations=[], parents=tuple(parents))
                    parents.append(current)
                attr = None
            elif current:
                if match := attr_pattern.match(line):
                    attr, form, value = match.groups()
                    current['attrs'][attr] = (form,value)
                if attr in ('ranges','location'):
                    for first,last,expr in ranges_pattern.findall(line):
                        interval = int(first,16),int(last,16)
                        if interval[0] < interval[1]:
                            if attr == 'ranges':
                                current['ranges'].append(interval)
                            else:
                                expression = expr.strip()
                                if expression.endswith(')') and expression.count(')') > expression.count('('):
                                    expression = expression[:-1]
                                current['locations'].append((*interval, expression))
        if current:
            yield current

def attribute(die, key):
    return die['attrs'].get(key, ('',''))[1]

def address_ranges(die):
    if die['ranges']:
        return die['ranges']
    match = re.search(r'0x[0-9a-f]+(?=\)|$)',attribute(die,'low_pc'))
    end = re.search(r'0x[0-9a-f]+(?=\)|$)',attribute(die,'high_pc'))
    if match and end:
        lo, hi = int(match[0],16),int(end[0],16)
        if die['attrs']['high_pc'][0] not in ('DW_FORM_addr','DW_FORM_addrx','DW_FORM_addrx1','DW_FORM_addrx2','DW_FORM_addrx3','DW_FORM_addrx4'):
            hi += lo
        if lo and lo < hi:
            return [(lo,hi)]
    return []

def label(die):
    for key in ('name','abstract_origin','specification'):
        if m := re.search(r'"([^"]+)"',attribute(die,key)):
            return m[1]
    return ''

