# Reviewer M, round 1. presence_table.py : tables of the presence statistic (presence_measure.py results) -> stdout (markdown)
# and reviews/M1/presence_rows.csv.
import re, glob, pickle, json
import numpy as np
M1 = '/lab/reviews/M1'; LAB = '/lab'; PD = '/tmp/reviewM/presence'
R = {}
for f in sorted(glob.glob(f'{PD}/res_*.pkl')):
    r = pickle.load(open(f, 'rb')); R[(r['w'], r['v'])] = r
base = json.load(open('/tmp/reviewM/out/base.json'))['women']
# lab table (2) of work/time13.txt
lab13 = {}
for line in open(f'{LAB}/work/time13.txt'):
    m = re.match(r'\s+(w\d\d) (CC|MLO)\s+(TARGET|false)\s+score\s+([-\d.]+) k\s+(\d+) s\s+([-\d.]+) \| matched\s+(\d+) \| NFA_match\s+(\S+) \|', line)
    if m: lab13.setdefault((m[1], m[2]), []).append(dict(score=float(m[4]), k=int(m[5]), j=int(m[7]), nfa=float(m[8]), tg=m[3] == 'TARGET'))
# reproduction (time_exchangeability.md, B4) for groups not in the lab table
b4 = {}
txt = open(f'{M1}/time_exchangeability.md').read().split('## B4')[1].split('\n## ')[0]
for line in txt.splitlines():
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if len(c) == 18 and re.match(r'w\d\d', c[0]) and c[1] in ('CC', 'MLO'):
        b4.setdefault((c[0], c[1]), []).append(dict(score=float(c[3]), k=int(c[4]), j=int(c[6]), nfa=float(c[7]), tg=c[2] == 'T'))
# final false regions
line = [l for l in open(f'{M1}/sweep_downstream.md') if l.startswith('Base false regions')][0]
FF = [(m[1], m[2], float(m[3]), float(m[4])) for m in re.finditer(r'(w\d\d):(CC|MLO)@\((\d+),(\d+)\)', line)]

rows = []; wchk = []
for w in sorted(base):
    for v in ('CC', 'MLO'):
        if (w, v) not in R: continue
        r = R[(w, v)]; wchk.append((w, v, r['wcheck']))
        assert len(r['groups']) == len(base[w][v+'_recent']['groups'])
        for g, b in zip(r['groups'], base[w][v+'_recent']['groups']):
            assert abs(g['score']-b[2]) < 1e-6
            L = [x for x in lab13.get((w, v), []) if abs(x['score']-g['score']) < 0.006]
            B = [x for x in b4.get((w, v), []) if abs(x['score']-g['score']) < 0.006]
            src = 'lab' if L else 'B4'; x = (L or B)[0]
            ff = [f for f in FF if f[0] == w and f[1] == v and np.hypot(f[2]-g['cy'], f[3]-g['cx'])*r['pxr'] <= 5.0]
            d1, d2 = g[1.0], g[2.0]; rat = d1['ratio']
            rows.append(dict(w=w, v=v, tg=x['tg'], tgd=g['dT'] <= 2.0, src=src, ff=bool(ff), score=g['score'], k=g['k'], j=x['j'], nfa=x['nfa'],
                             F=d1['F'], p=d1['p'], t=float(np.hypot(*d1['t'])), F2=d2['F'], p2=d2['p'], t2=float(np.hypot(*d2['t'])),
                             n08=int((rat >= 0.8).sum()), n03=int((rat <= 0.3).sum()), medr=float(np.median(rat)),
                             nd=len(d1['Fnull']), pitch=d1['pitch'], fnmed=float(np.median(d1['Fnull'])) if len(d1['Fnull']) else np.nan,
                             fnmax=float(d1['Fnull'].max()) if len(d1['Fnull']) else np.nan,
                             fn2med=float(np.median(d2['Fnull'])) if len(d2['Fnull']) else np.nan, fn2max=float(d2['Fnull'].max()) if len(d2['Fnull']) else np.nan,
                             Fz=d1['Fzone'], xz=d1['xzone'], dz=d1['dzone'], Fz2=d2['Fzone'], xz2=d2['xzone'], dz2=d2['dzone'],
                             cy=g['cy'], cx=g['cx'], c=g['c'], pxp=r['pxp']))


def f(x, n=2): return 'nan' if x is None or (isinstance(x, float) and np.isnan(x)) else f'{x:.{n}f}'


print('## 1. W check\n')
allc = [c for _, _, c in wchk]
print(f"Prior images of the {len(wchk)} (woman, view) pairs with recent groups: W_o recomputed from the raw image with the calls of detect.grains "
      f"(field, breast_mask, _fit, anamorphosis, grey_opening by disc(5), the skin-band and border zeroing, down2), read at the "
      f"{sum(c['n'] for c in allc)} grain positions of the cached grain tables: max |W_o - W| = {max(c['max'] for c in allc):.3g}, "
      f"grains with |difference| > 1e-3: {sum(c['n_gt_1e3'] for c in allc)}.\n")
print('| pair | grains | max abs diff |'); print('|---|---|---|')
for w, v, c in wchk: print(f"| {w} {v} | {c['n']} | {c['max']:.2g} |")
print()
nlab = sum(r['src'] == 'lab' for r in rows); dis = [(r['w'], r['v'], f(r['score'])) for r in rows if r['tg'] != r['tgd']]
print(f'## 2. Groups\n\n{len(rows)} recent groups ({nlab} of work/time13.txt table (2), {len(rows)-nlab} extra from B4 of time_exchangeability.md, marked "x"). '
      f'Label = lab table (TARGET/false); for the extra rows, centroid within 2 mm of region_mask. Lab label vs 2 mm rule disagreements: {dis or "none"}.')
print('FF = one of the 15 final false regions of the operator (sweep_downstream.md, centre within 5 mm). '
      'F, p, |t*| with rho = 1 mm; F2, p2 with rho = 2 mm. ratio = min(1, D_{o_i}(x*+q_i)/W_i) at the arg-max x* of F; n>=.8, n<=.3, med ratio.'
      ' null: number of 15 mm discs (pitch 30 mm hexagonal unless marked), median / max of F_null (rho 1) and of F2_null (rho 2).\n')
hdr = ('| woman | view | label | FF | score | k | lab j | NFA_match | F | p | \\|t*\\| mm | F2 | p2 | n ratio>=0.8 | n ratio<=0.3 | med ratio | '
       '#discs | F_null med / max | F2_null med / max |')
print(hdr); print('|' + '---|'*(hdr.replace('\\|', '').count('|')-1))
for r in rows:
    print(f"| {r['w']} | {r['v']}{' **(frame broken)**' if (r['w'], r['v']) == ('w21', 'MLO') else ''} | {'TARGET' if r['tg'] else 'false'}{' x' if r['src'] == 'B4' else ''} | "
          f"{'FF' if r['ff'] else ''} | {f(r['score'])} | {r['k']} | {r['j']} | {r['nfa']:.2g} | {f(r['F'])} | {f(r['p'], 3)} | {f(r['t'], 1)} | {f(r['F2'])} | "
          f"{f(r['p2'], 3)} | {r['n08']} | {r['n03']} | {f(r['medr'])} | {r['nd']}{'' if r['pitch'] == 30 else ' (pitch 20)'} | {f(r['fnmed'])} / {f(r['fnmax'])} | "
          f"{f(r['fn2med'])} / {f(r['fn2max'])} |")
print('\n### w21 MLO (prior nipple estimate at the top border): maximum of M over the whole prior zone (points >= 6 mm inside the edge)\n')
print('| group | F (operator frame) | max M over zone (rho 1) | at prior row, col (px) | distance from c (mm) | max M2 over zone (rho 2) | at row, col | distance (mm) |')
print('|---|---|---|---|---|---|---|---|')
for r in rows:
    if (r['w'], r['v']) != ('w21', 'MLO'): continue
    rc = lambda x: f"{x[0]/r['pxp']-0.5:.0f}, {x[1]/r['pxp']-0.5:.0f}"
    print(f"| {r['w']} {r['v']} {'TARGET' if r['tg'] else 'false'} {f(r['score'])} | {f(r['F'])} | {f(r['Fz'])} | {rc(r['xz'])} | {f(r['dz'], 1)} | {f(r['Fz2'])} | {rc(r['xz2'])} | {f(r['dz2'], 1)} |")
print('\n(For every group, the maximum of M over the whole prior zone is in presence_rows.csv, columns Fzone, Fzone2.)\n')

# ---------------------------------------------------------------- summary
print('## 3. Summary\n')
SETS = [('TARGET (lab table, 36)', lambda r: r['src'] == 'lab' and r['tg']), ('false (lab table, 21)', lambda r: r['src'] == 'lab' and not r['tg']),
        ('15 final false regions', lambda r: r['ff']), ('false, not final (lab table)', lambda r: r['src'] == 'lab' and not r['tg'] and not r['ff']),
        ('extra 6 (score < 0.3, all false)', lambda r: r['src'] == 'B4'), ('all false incl. extra (27)', lambda r: not r['tg'])]


def q5(x):
    x = np.asarray(x, float)
    return f"{f(x.min())} / {f(np.percentile(x, 25))} / {f(np.median(x))} / {f(np.percentile(x, 75))} / {f(x.max())}" if len(x) else '-'


print('Distribution: min / Q1 / median / Q3 / max.\n')
print('| set | n | F | F2 | p | p2 |'); print('|---|---|---|---|---|---|')
for nm, s in SETS:
    S = [r for r in rows if s(r)]
    print(f"| {nm} | {len(S)} | {q5([r['F'] for r in S])} | {q5([r['F2'] for r in S])} | {q5([r['p'] for r in S])} | {q5([r['p2'] for r in S])} |")
print('\nCounts by thresholds (F >= 0.8, F2 >= 0.8, p <= 0.1; p is the rho = 1 placement p-value).\n')
cells = [(a, b, c) for a in (True, False) for b in (True, False) for c in (True, False)]
print('| set | ' + ' | '.join(f"F{'>=' if a else '<'}.8 F2{'>=' if b else '<'}.8 p{'<=' if c else '>'}.1" for a, b, c in cells) + ' | F>=.8 | F2>=.8 | p<=.1 | F>=.8 & p<=.1 |')
print('|---|' + '---|'*(len(cells)+4))
for nm, s in SETS:
    S = [r for r in rows if s(r)]
    cnt = [sum((r['F'] >= 0.8) == a and (r['F2'] >= 0.8) == b and (r['p'] <= 0.1) == c for r in S) for a, b, c in cells]
    print(f"| {nm} (n {len(S)}) | " + ' | '.join(str(x) for x in cnt) + f" | {sum(r['F'] >= 0.8 for r in S)} | {sum(r['F2'] >= 0.8 for r in S)} | "
          f"{sum(r['p'] <= 0.1 for r in S)} | {sum(r['F'] >= 0.8 and r['p'] <= 0.1 for r in S)} |")
print()
for nm, s in (('TARGET groups with F >= 0.8', lambda r: r['tg'] and r['F'] >= 0.8), ('final false regions with F >= 0.8', lambda r: r['ff'] and r['F'] >= 0.8),
              ('TARGET groups with F2 >= 0.8', lambda r: r['tg'] and r['F2'] >= 0.8), ('final false regions with F2 >= 0.8', lambda r: r['ff'] and r['F2'] >= 0.8)):
    S = [r for r in rows if s(r)]
    print(f"- {nm} ({len(S)}): " + (', '.join(f"{r['w']} {r['v']} score {f(r['score'])} (F {f(r['F'])}, F2 {f(r['F2'])}, p {f(r['p'], 3)}, k {r['k']})" for r in S) or 'none'))
print()
ffm = [x for x in FF if not any(r['ff'] and r['w'] == x[0] and r['v'] == x[1] and np.hypot(x[2]-r['cy'], x[3]-r['cx'])*0.07 <= 5.5 for r in rows)]
print(f"final false regions identified with a group: {sum(r['ff'] for r in rows)} of {len(FF)}; not identified: {ffm or 'none'}\n")
import csv
keys = ['w', 'v', 'tg', 'tgd', 'src', 'ff', 'score', 'k', 'j', 'nfa', 'F', 'p', 't', 'F2', 'p2', 't2', 'n08', 'n03', 'medr', 'nd', 'pitch', 'fnmed', 'fnmax',
        'fn2med', 'fn2max', 'Fz', 'dz', 'Fz2', 'dz2', 'cy', 'cx']
with open(f'{M1}/presence_rows.csv', 'w', newline='') as fh:
    wr = csv.writer(fh); wr.writerow([k if k not in ('Fz', 'Fz2') else {'Fz': 'Fzone', 'Fz2': 'Fzone2'}[k] for k in keys])
    for r in rows: wr.writerow([r[k] for k in keys])
