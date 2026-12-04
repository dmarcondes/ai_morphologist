import re, collections
V = ['NOT FOUND', 'MISMATCH', 'ROUNDING', 'SCOPE', 'DERIVED', 'MATCH']
rows = []
for line in open('table.md'):
    if not line.startswith('| ') or line.startswith('| tex:line') or line.startswith('| line |'): continue
    cells = [c.strip() for c in line.strip().strip('|').split(' | ')]
    last = cells[-1]
    first = next((v for v in V if last.startswith(v)), None)
    found = [v for v in V if v in last]
    nonmatch = [v for v in V[:-1] if v in last]
    prim = first if first and first != 'MATCH' else (nonmatch[0] if nonmatch else (first or 'MATCH'))
    rows.append((cells[0], prim, line.strip()))
c = collections.Counter(p for _, p, _ in rows)
print(c, sum(c.values()))
with open('nonmatch.md', 'w') as f:
    for loc, p, l in rows:
        if p not in ('MATCH', 'DERIVED'):
            f.write(l + '\n')
with open('derived.md', 'w') as f:
    for loc, p, l in rows:
        if p == 'DERIVED': f.write(l + '\n')
