# k24_rules.py : K24 (i) and E's condition F. Every rule of round 2 in the order it was entered: the run before and after it, the four error
# counts on the odd- and on the even-numbered women, and the answer regions on recent images gained (+) / lost (-), separately for the women
# named in the rule's entry (motivating or acceptance cases, work/STATE.md) and for all the others. T = the region finds a target, F = it does not.
import sys, math, numpy as np
sys.path.insert(0, 'work/lab'); sys.path.insert(0, 'work/scripts')
from evalreg import evaluate
from r2_eval import load, answers, status, IM, WOMEN
RULES = [('K14 field and mask (fine mask, clipped border sets, ATTACH)', 'A0', 'A3', 'w10 w25 w36 w19 w35 w21'),
         ('K7 nipple by prominence', 'A3', 'A4', 'w21 w19 w13 w37'),
         ('K11 one-to-one view pairs', 'A4', 'A5', 'w34'),
         ('K1-K4 objects: bodies, one object by geometry, coarse = body, groups count objects', 'A5', 'B3', 'w18 w38 w27 w23 w01 w09 w34 w08 w28'),
         ('K8-K10 registration, registered group rule, single new body', 'B3', 'C1', 'w25 w38 w12 w18 w15 w14 w17 w09 w11'),
         ('K11 between exams (one object is not two)', 'C1', 'C2', 'w15 w17 w03 w38'),
         ('frame rules only where the exams do not register', 'C2', 'C3unregistered', 'w08 w09'),
         ('K6 shrinkage of b', 'C3unregistered', 'K6shrink', ''),
         ('K21 pooled tail shape', 'K6shrink', 'K21shape', ''),
         ('K15 additive reference T^x (+ one disc)', 'K21shape', 'X1d', '')]
runs = {}
def get(t):
    if t not in runs:
        R = load(f'work/r2/out_{t}'); ans = answers(R); st = {k: status(k[0], k[1], v)[1] for k, v in ans.items() if 'recent' in k[1]}; runs[t] = (ans, st)
    return runs[t]
def counts(ans, women):
    e = evaluate({k: v for k, v in ans.items() if 'recent' in k[1] and k[0] in women}, women)
    return '%d/%d/%d/%d' % (e['regions_missed'], e['regions_false'], len(e['women_missed']), len(e['women_false']))
ODD = [w for w in WOMEN if int(w[1:]) % 2]; EVEN = [w for w in WOMEN if int(w[1:]) % 2 == 0]
print('counts = target regions missed / false regions / women missed / false women (recent exams); odd women: 19, even women: 19')
for name, a, b, named in RULES:
    A, sa = get(a); B, sb = get(b); named = named.split()
    print(f'\n{name}  [{a} -> {b}]')
    print('  all 38: %s -> %s | odd: %s -> %s | even: %s -> %s' % (counts(A, WOMEN), counts(B, WOMEN), counts(A, ODD), counts(B, ODD), counts(A, EVEN), counts(B, EVEN)))
    ch = {True: [], False: []}
    for w in WOMEN:
        for im in IM[:2]:
            ra, rb = A[(w, im)], B[(w, im)]; px = 0.07
            ua = [i for i, r in enumerate(ra) if not any(math.hypot(r[0]-q[0], r[1]-q[1]) <= 2/px for q in rb)]
            ub = [i for i, r in enumerate(rb) if not any(math.hypot(r[0]-q[0], r[1]-q[1]) <= 2/px for q in ra)]
            for i in ua: ch[w in named].append('- %s %s (%.0f,%.0f) %.2f %s' % (w, im[:-7], *ra[i], 'T' if sa[(w, im)][i] >= 0 else 'F'))
            for i in ub: ch[w in named].append('+ %s %s (%.0f,%.0f) %.2f %s' % (w, im[:-7], *rb[i], 'T' if sb[(w, im)][i] >= 0 else 'F'))
    print('  women named in the entry (%s): %s' % (' '.join(named) or 'none', '; '.join(ch[True]) or 'no change'))
    o = ch[False]; nT = lambda s, L: sum(1 for c in L if c[0] == s and c.endswith('T')); nF = lambda s, L: sum(1 for c in L if c[0] == s and c.endswith('F'))
    print('  all other women: true regions +%d -%d, false regions +%d -%d: %s' % (nT('+', o), nT('-', o), nF('+', o), nF('-', o), '; '.join(o) or 'no change'))
