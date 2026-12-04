# k15_tab.py : K15 table from work/r2/k15/<w>.pkl (k15_cross.py). Fine objects of octaves 0-1, S >= ln 7 (and S >= 0), by population.
import sys, re, pickle, numpy as np
WOMEN = ['w%02d' % i for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
NOREG = set('w04 w05 w06 w10 w12 w13 w16 w20 w22 w24 w26 w29 w30 w32 w33 w35 w36 w37 w38'.split())      # k21_calib.py
R = []; chk = 0
for w in WOMEN:
    r = pickle.load(open(f'work/r2/k15/{w}.pkl', 'rb'))
    if len(r): R.append(np.c_[np.full(len(r), int(w[1:])), r]); chk = max(chk, np.abs(r[:, -1]).max())
R = np.concatenate(R); wn, ii, Y, X, k, j, W, T, l1, l2, l3, S, Sx, pt, inreg = R[:, :15].T
print('fine objects with S >= 0 measured: %d | replication of the front end: max |W - T - gamma(peak)| = %.4f' % (len(R), chk))
prior = ii >= 2; noreg = np.array([('w%02d' % v) in NOREG for v in wn]); away = (pt == 0) | (pt == -1)
POP = (('TISSUE: priors + recent of women without target regions, >= 8 px from paint', away & (prior | noreg)),
       ('  of which images of women without target regions, recent', away & ~prior & noreg),
       ('CALCIUM: within 4 px of paint, outside target regions', (pt == 1) & (inreg == 0)),
       ('within 4 px of paint, inside target regions (recent)', (pt == 1) & (inreg == 1) & ~prior),
       ('recent of women with target regions, >= 8 px from paint (not design material)', away & ~prior & ~noreg))
def auc(a, b):
    if len(a) == 0 or len(b) == 0: return float('nan')
    return float(np.mean([(x > b).mean()+0.5*(x == b).mean() for x in a]))
for lev, nm in ((np.log(7), 'answers (S >= ln 7)'), (0.0, 'S >= 0')):
    print('\n%s: population | n | l3 (second fibre) quartiles | share l3 = 0 | l3 >= T/4 | l3 >= T/2 | removed by T^x (S^x < ln 7) | arm 2 >= T/2 (the grain sits on a fibre)' % nm)
    for name, sel in POP:
        s = sel & (S >= lev); n = int(s.sum())
        if n == 0: print('  %-80s | 0' % name); continue
        q = np.percentile(l3[s], [25, 50, 75]); rem = (Sx[s] < np.log(7)).mean() if lev > 0 else float('nan')
        print('  %-80s | %3d | %.1f %.1f %.1f | %.2f | %.2f | %.2f | %.2f | %.2f' % (name, n, *q, (l3[s] == 0).mean(), (l3[s] >= T[s]/4).mean(), (l3[s] >= T[s]/2).mean(), rem, (l2[s] >= T[s]/2).mean()))
    a = POP[2][1] & (S >= lev); b = POP[0][1] & (S >= lev)
    print('  AUC calcium over tissue: S %.3f | S^x %.3f | -l3/T %.3f   (n %d, %d)' % (auc(S[a], S[b]), auc(Sx[a], Sx[b]), auc(-l3[a]/T[a], -l3[b]/T[b]), a.sum(), b.sum()))
print('\nthe fine K18 tiles (reading blind to this measure): no | read | kind | T | arm1 arm2 l3 | l3/T | S -> S^x')
lab = {}
for l in open('work/r2/k18_reading.txt'):
    if l[0] != '#': p = [x.strip() for x in l.split('|')]; lab[int(p[0])] = (p[1], p[2])
for l in open('work/r2/k18_sheet.txt'):
    if l[0] == '#': continue
    p = [x.strip() for x in l.split('|')]; m = re.match(r'(w\d+) (\w+)\s*\(\s*(\d+),\s*(\d+)\)', p[1])
    if p[3] != 'fine': continue
    s = (wn == int(m.group(1)[1:])) & (ii == IM.index(m.group(2))) & (np.hypot(Y-int(m.group(3)), X-int(m.group(4))) <= 3)
    if not s.any(): print('  %2d | %s | %-16s | not measured (S < 0 under the adopted score, or held by a body)' % (int(p[0]), *lab[int(p[0])])); continue
    i = np.nonzero(s)[0][0]; print('  %2d | %s | %-16s | %5.1f | %4.1f %4.1f %4.1f | %.2f | %4.1f -> %4.1f' % (int(p[0]), *lab[int(p[0])], T[i], l1[i], l2[i], l3[i], l3[i]/T[i], S[i], Sx[i]))
