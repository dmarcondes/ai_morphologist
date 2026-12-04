import re
L = open('/lab_writer/writer/work/minimal_group.txt').read().splitlines()
def table(start):
    t = {}
    for i in range(start+2, start+12):
        n, rest = L[i].split('|'); t[int(n)] = (rest.split(), i+1)
    return t
idx = [i for i, l in enumerate(L) if l.startswith('smallest k, uniform')]
lt1, le4 = table(idx[0]), table(idx[1])
tex = open('/lab_writer/writer/tex/50_failures.tex').read().splitlines()
cols = ['1mm(0.9)', '2mm(1.9)', '4mm(3.9)', '8mm(7.9)']
for ln in range(32, 38):
    cells = [c.strip().strip('$') for c in tex[ln-1].rstrip('\\').split('&')]
    n = int(cells[0]); a = cells[1:5]; b = cells[5:9]
    for name, vals, t in (('NFA<1', a, lt1), ('NFA<=1/4', b, le4)):
        row, fl = t[n]
        for j, v in enumerate(vals):
            src = row[j+1]; v2 = v.replace('--', '-')
            print(f'50_failures.tex:{ln} | n={n} {name} {cols[j]} = {v} | minimal_group.txt:{fl} = {src} | {"MATCH" if v2 == src else "MISMATCH"}')
