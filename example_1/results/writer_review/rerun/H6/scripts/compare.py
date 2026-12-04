# compare.py <writer particles.py> <front txt>... -- <shape txt>... -- <json files>...
# Reads B_PRIOR / G_SHAPE literals from the operator source (ast, no import), and compares with saved outputs.
import ast, re, sys, json

def literal(src, name):
    tree = ast.parse(open(src).read())
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(getattr(t, 'id', None) == name for t in n.targets):
            return ast.literal_eval(n.value)
    raise KeyError(name)

TL = ('T8', 'T15', 'T30')

def front_txt(path):
    out = {}
    for line in open(path):
        m = re.match(r'\s+\((\d), (T\d+)\): b median ([\d.]+) \| sd ln b [\d.]+ \| sampling [\d.]+ \| tau ([\d.]+)', line)
        if m: out[(int(m.group(1)), TL.index(m.group(2)))] = (float(m.group(3)), float(m.group(4)))
    return out

def shape_txt(path):
    txt = open(path).read(); i = txt.index('G_SHAPE = ')
    return ast.literal_eval(txt[i+len('G_SHAPE = '):].strip())

def cmp_bprior(code, other, label):
    diffs = []; mx = 0.0
    for c in sorted(code):
        if c not in other: diffs.append((c, 'missing')); continue
        for k, nm in enumerate(('b0', 'tau')):
            d = abs(code[c][k]-other[c][k]); mx = max(mx, d)
            if round(code[c][k], 3) != round(other[c][k], 3): diffs.append((c, nm, code[c][k], round(other[c][k], 6)))
    extra = [c for c in other if c not in code]
    print(f'B_PRIOR vs {label}: max |diff| {mx:.6f}; entries differing at 3 decimals: {len(diffs)}; extra cells in other: {extra}')
    for d in diffs: print('   ', d)

def cmp_gshape(code, other, label):
    diffs = []; mx = 0.0; nent = 0
    for c in sorted(code):
        a = code[c]; b = other.get(c)
        if b is None: diffs.append((c, 'missing')); continue
        if len(a) != len(b): diffs.append((c, 'length', len(a), len(b)))
        for i in range(min(len(a), len(b))):
            nent += 1; d = abs(a[i]-b[i]); mx = max(mx, d)
            if round(a[i], 3) != round(b[i], 3): diffs.append((c, 'x=%.1f' % (0.5*i), a[i], b[i]))
    print(f'G_SHAPE vs {label}: compared entries {nent}; max |diff| {mx:.6f}; entries differing at 3 decimals (or length): {len(diffs)}')
    for d in diffs: print('   ', d)

args = sys.argv[1:]; src = args[0]; rest = args[1:]
groups = [[]]
for a in rest:
    if a == '--': groups.append([])
    else: groups[-1].append(a)
while len(groups) < 3: groups.append([])
BP = literal(src, 'B_PRIOR'); GS = literal(src, 'G_SHAPE')
print('operator source:', src, '| B_PRIOR cells', len(BP), '| G_SHAPE cells', len(GS), 'lengths', {c: len(v) for c, v in GS.items()})
for p in groups[0]: cmp_bprior(BP, front_txt(p), p)
for p in groups[1]: cmp_gshape(GS, shape_txt(p), p)
for p in groups[2]:
    J = json.load(open(p)); D = {tuple(int(x) for x in k.split(',')): v for k, v in J.items()}
    if all(isinstance(v, list) and len(v) == 2 for v in D.values()) and len(D) == 12 and 'G' not in p: cmp_bprior(BP, D, p + ' (json, full precision)')
    else: cmp_gshape(GS, D, p + ' (json, 4 decimals)')
