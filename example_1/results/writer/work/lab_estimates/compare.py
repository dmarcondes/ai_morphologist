import ast, json, re, sys, difflib
ROOT = sys.argv[1]; O = ROOT+'/writer/work/lab_estimates'; LW = ROOT+'/lab/work'
def lit(f, name):
    for n in ast.parse(open(f).read()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', None) == name: return ast.literal_eval(n.value)
def ndiff(a, b):
    A = open(a).read().splitlines(); B = open(b).read().splitlines()
    return sum(1 for x, y in zip(A, B) if x != y) + abs(len(A)-len(B)), len(A), len(B)
P = ROOT+'/writer/operator/particles.py'; BP = lit(P, 'B_PRIOR'); GS = lit(P, 'G_SHAPE')
TL = ['T8', 'T15', 'T30']
def prior_txt(f):     # section C of k21_front stdout -> {(k, j): (b0, tau)} as printed (3 decimals)
    out = {}
    for ln in open(f):
        m = re.match(r'\s+\((\d), (T\d+)\): b median ([\d.]+) \|.*\| tau ([\d.]+) \|', ln)
        if m: out[(int(m[1]), TL.index(m[2]))] = (float(m[3]), float(m[4]))
    return out
def prior_json(f): return {tuple(int(x) for x in k.split(',')): tuple(v) for k, v in json.load(open(f)).items()}
def cmpB(D, name):
    keys = sorted(set(BP) | set(D)); miss = [k for k in keys if k not in D or k not in BP]
    d = [abs(BP[k][i]-D[k][i]) for k in keys if k in D and k in BP for i in (0, 1)]
    eq = sum(1 for k in keys if k in D and k in BP for i in (0, 1) if BP[k][i] == D[k][i])
    eq3 = sum(1 for k in keys if k in D and k in BP for i in (0, 1) if BP[k][i] == round(D[k][i], 3))
    print(f'  B_PRIOR vs {name}: {len(d)} numbers compared, exactly equal {eq}, equal after rounding to 3 dec. {eq3}, max |diff| {max(d):.6f}, missing {miss}')
print('== B_PRIOR (writer/operator/particles.py) : %d cells, %d numbers' % (len(BP), 2*len(BP)))
cmpB(prior_txt(O+'/k21_front_x1.txt'), 're-run stdout section C (printed %.3f)')
cmpB(prior_json(O+'/k6_prior_b_x1.json'), 're-run k6_prior_b_x1.json (full precision)')
cmpB(prior_txt(LW+'/r2/k21_front_x1.txt'), 'lab r2/k21_front_x1.txt')
cmpB(prior_json(LW+'/r2/k6_prior_b_x1.json'), 'lab r2/k6_prior_b_x1.json')
for f in ('r2/k21_front_b3.txt',):
    cmpB(prior_txt(LW+'/'+f), 'lab '+f)
for f in ('r2/k6_prior_b_b3.json', 'r2/k6_prior_b.json'):
    cmpB(prior_json(LW+'/'+f), 'lab '+f)
print('  re-run json == lab k6_prior_b_x1.json bytes:', open(O+'/k6_prior_b_x1.json', 'rb').read() == open(LW+'/r2/k6_prior_b_x1.json', 'rb').read())
n, a, b = ndiff(O+'/k21_front_x1.txt', LW+'/r2/k21_front_x1.txt'); print(f'  re-run stdout vs lab k21_front_x1.txt: {n} differing lines of {a}/{b}')
for i, (x, y) in enumerate(zip(open(O+'/k21_front_x1.txt').read().splitlines(), open(LW+'/r2/k21_front_x1.txt').read().splitlines()), 1):
    if x != y: print(f'    line {i}: re-run | {x.strip()}\n    line {i}: lab    | {y.strip()}')

def G_txt(f):
    s = open(f).read(); return ast.literal_eval(s[s.index('G_SHAPE = ')+10:].strip())
def G_json(f): return {tuple(int(x) for x in k.split(',')): tuple(v) for k, v in json.load(open(f)).items()}
def cmpG(D, name, r=None):
    tot = sum(len(v) for v in GS.values()); lens = {k: (len(GS[k]), len(D.get(k, ()))) for k in GS}
    d = [abs(GS[k][i]-D[k][i]) for k in GS if k in D for i in range(min(len(GS[k]), len(D[k])))]
    eq = sum(1 for k in GS if k in D for i in range(min(len(GS[k]), len(D[k]))) if GS[k][i] == (round(D[k][i], r) if r else D[k][i]))
    print(f'  G_SHAPE vs {name}: code entries {tot}, common compared {len(d)}, equal{" after rounding to %d dec." % r if r else " exactly"} {eq}, '
          f'max |diff| {max(d):.4f}, lengths code/other {"all equal" if all(a == b for a, b in lens.values()) else lens}')
print('== G_SHAPE (writer/operator/particles.py) : %d cells, %d entries, lengths %s' % (len(GS), sum(len(v) for v in GS.values()), [len(v) for v in GS.values()]))
cmpG(G_txt(O+'/k21_shape_x1.txt'), 're-run stdout literal (printed %.3f)')
cmpG(G_json(O+'/k21_G_x1.json'), 're-run k21_G_x1.json (4 dec.)', 3)
cmpG(G_json(O+'/k21_G_x1.json'), 're-run k21_G_x1.json (4 dec.)')
cmpG(G_txt(LW+'/r2/k21_shape_x1.txt'), 'lab r2/k21_shape_x1.txt')
cmpG(G_txt(LW+'/r2/k21_shape_b3.txt'), 'lab r2/k21_shape_b3.txt')
for f in ('r2/k21_G_b3.json', 'r2/k21_G.json'): cmpG(G_json(LW+'/'+f), 'lab '+f, 3)
print('  re-run json == lab k21_G_x1.json bytes:', open(O+'/k21_G_x1.json', 'rb').read() == open(LW+'/r2/k21_G_x1.json', 'rb').read())
n, a, b = ndiff(O+'/k21_shape_x1.txt', LW+'/r2/k21_shape_x1.txt'); print(f'  re-run stdout vs lab k21_shape_x1.txt: {n} differing lines of {a}/{b}')

def k10(f):
    L = open(f).read().splitlines(); rows = {}
    sec = 'NEW'
    for i, ln in enumerate(L, 1):
        if ln.startswith("NEW'"): sec = "NEW'"
        m = re.match(r'\s+([\d.]+)-\s*([\d.]+) \| \(([\d.]+), ([\d.]+)\] \|\s*(\d+)/\s*(\d+) \|\s*(\d+)/\s*(\d+) \|\s*(\d+)/\s*(\d+)', ln)
        if m: rows[(sec, float(m[1]), m[3])] = (i, tuple(int(m[j]) for j in range(5, 11)))
    bodies = [(i, ln.strip()) for i, ln in enumerate(L, 1) if re.match(r'\s+w\d\d ', ln)]
    return L, rows, bodies
qsrc = [ln for ln in open(ROOT+'/writer/operator/temporal.py') if ln.startswith('Q_NEW')][0].split('#')[0].strip()
print('== Q_NEW (writer/operator/temporal.py):', qsrc, '=', eval(qsrc.split('=')[1]))
for nm, f in (('re-run', O+'/k10_new_b3.txt'), ('lab', LW+'/r2/k10_new_b3.txt'), ('lab x1', LW+'/r2/k10_new_x1.txt')):
    L, R, B = k10(f); print(f'  {nm} {f.replace(ROOT+"/", "")}: line 1: {L[0][:75]}')
    for sec in ('NEW', "NEW'"):
        fo = [R[(sec, lo, '0')] for lo in (1.0, 3.0)]
        print(f'    {sec} area >= 1 mm2, NFA_reg (0, 0.01]: lines {[x[0] for x in fo]} forward outside {"+".join("%d/%d" % x[1][:2] for x in fo)} = {sum(x[1][0] for x in fo)}/{sum(x[1][1] for x in fo)}'
              f' | forward in regions {"+".join("%d/%d" % x[1][2:4] for x in fo)} | reversed {"+".join("%d/%d" % x[1][4:6] for x in fo)} = {sum(x[1][4] for x in fo)}/{sum(x[1][5] for x in fo)}')
    for i, b in B:
        m = re.search(r'area\s+([\d.]+).*in target region (\d) NFA_reg ([\d.e+-]+)', b)
        if float(m[1]) >= 1 and float(m[3]) <= 0.01 and m[2] == '0': print(f'    NEW\'/GONE\' body >= 1 mm2, NFA_reg <= 0.01, outside regions, line {i}: {b}')
L1, R1, _ = k10(O+'/k10_new_b3.txt'); L2, R2, _ = k10(LW+'/r2/k10_new_b3.txt')
diffrows = [(k, R1[k], R2.get(k)) for k in R1 if R1[k][1] != R2.get(k, (0, None))[1]]
print('  re-run vs lab k10_new_b3.txt: table rows differing:', len(diffrows))
for k, a, b in diffrows: print(f'    {k[0]} area from {k[1]} NFA ({k[2]},..]: re-run line {a[0]} {a[1]} | lab line {b[0]} {b[1]}')
n, a, b = ndiff(O+'/k10_new_b3.txt', LW+'/r2/k10_new_b3.txt'); print(f'  re-run stdout vs lab: {n} differing lines (line by line) of {a}/{b}')
k, nn = 1, 30+34; print(f'  Q_NEW from counts: (k + 1/2)/(n + 1) with k = {k} (reversed 1/34; forward 0/30 after dropping the two w18 painted bodies), n = 30 + 34 = {nn}: {(k+.5)/(nn+1)!r}; equals 1.5/65: {(k+.5)/(nn+1) == 1.5/65}')
import numpy as np, pickle
REG = pickle.load(open(LW+'/r2/k10_reg_b3.pkl', 'rb')); T = np.load(O+'/k10_new_b3.npy')
reg = sorted(k for k, r in REG.items() if r['nfa'] <= 0.01); print(f'  material: {len(REG)} pairs (woman, view) in k10_reg_b3.pkl; NFA_reg <= 1: {sum(r["nfa"] <= 1 for r in REG.values())}; NFA_reg <= 0.01: {len(reg)} pairs of {len(set(w for w, v in reg))} women {reg}')
s = (T[:, 6] >= 1) & (T[:, 3] <= 0.01)
for dr, nm in ((0, 'forward (recent bodies)'), (1, 'reversed (prior bodies)')):
    c = s & (T[:, 2] == dr); ws = sorted(set('w%02d' % x for x in T[c, 0]))
    print(f'    {nm} >= 1 mm2 at NFA_reg <= 0.01: {c.sum()} bodies (in target regions {int((c & (T[:, 8] == 1)).sum())}, on paint {int((c & (T[:, 9] == 1)).sum())}) from women {ws}')
print('  re-run k22_qnew == lab r2/k22_qnew.txt:', open(O+'/k22_qnew.txt').read() == open(LW+'/r2/k22_qnew.txt').read(), '|', open(O+'/k22_qnew.txt').readline().strip())

print('== SD_S (writer/operator/temporal.py) =', lit(ROOT+'/writer/operator/temporal.py', 'SD_S'))
for nm, f in (('re-run', O+'/time14.txt'), ('lab', LW+'/time14.txt')):
    for i, ln in enumerate(open(f), 1):
        m = re.match(r'(all|inside target regions|elsewhere): pairs (\d+) .*about the median ([\d.]+)', ln)
        if m: print(f'  {nm} line {i}: {m[1]}: pairs {m[2]}, 1.4826 MAD {m[3]}' + (f' | rounded to 1 dec. {round(float(m[3]), 1)} == SD_S: {round(float(m[3]), 1) == lit(ROOT+"/writer/operator/temporal.py", "SD_S")}, |diff| {abs(float(m[3])-3.9):.2f}' if m[1] == 'all' else ''))
print('  re-run time14.txt == lab work/time14.txt:', open(O+'/time14.txt').read() == open(LW+'/time14.txt').read())
