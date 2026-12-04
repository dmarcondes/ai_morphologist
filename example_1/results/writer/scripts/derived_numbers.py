"""Numbers of the report that are computed from a formula of the report and from outputs of other scripts.

    python3 -B scripts/derived_numbers.py [runs_dir] [operator_dir] > work/derived_numbers.txt

(1) Height left by the blur G_1 at the centre of a flat disc of diameter d: 1 - exp(-delta^2/8), delta = d / pixel (failure F3).
(2) The formula of failure F2 for a cluster alone, 77 n P(Bin(n-1, pi r^2/|Z|) >= k-1): the largest n at which it is under 1
    and under 1/4, and the smallest k, on the median zone and on the zones of the two images named in the report.
(3) The shift of the score at the answer threshold when the scale of the tail is wrong by 5 % (failure F10): ln_tail of the
    operator at the median abscissa x* of each cell at S = ln 7 (read from work/m_cells.txt).
(4) Q_NEW recounted with the lab's estimator on the counts of scripts/m_time.py (the counts are entered here from the last
    lines of work/m_time.txt and from lab/work/r2/k10_new_b3.txt), and the score of w18 under it.
(5) The rule `old` under SD_S = 11.9: the statistic dS sqrt(k) / SD_S of the groups of work/m_time.txt (e) with j = k."""
import os, sys, re, glob, pickle, json
import numpy as np
from scipy.stats import binom
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
runs = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work', 'runs', 'final')
opdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'operator')
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(opdir))
import particles, groups, temporal
print('# derived_numbers: runs', runs, '| operator', os.path.abspath(opdir))

print('\n(1) blur: share of the height of a flat disc of diameter d left at its centre by G_1, 1 - exp(-(d/a)^2/8)')
for a in (0.07, 0.0652):
    print('    pixel a = %.4f mm: ' % a + '; '.join('d = %.2f mm: %.3f' % (d, 1-np.exp(-(d/a)**2/8)) for d in (0.3, 0.2, 0.14, 0.1)))

print('\n(2) F(n, k, r) = N_tests n P(Bin(n-1, pi r^2/|Z|) >= k-1), N_tests = %d radii x %d thresholds = %d' % (len(groups.RADII), len(groups.THS), len(groups.RADII)*len(groups.THS)))
NT = len(groups.RADII)*len(groups.THS)
def F(n, k, r, Z): return NT*n*binom.sf(k-2, n-1, min(1.0, np.pi*r*r/Z))
def nmax(k, r, Z, lim, strict):
    n = k
    while (F(n+1, k, r, Z) < lim) if strict else (F(n+1, k, r, Z) <= lim): n += 1
    return n
def kmin(n, r, Z, lim, strict):
    for k in range(3, n+1):
        v = F(n, k, r, Z)
        if (v < lim) if strict else (v <= lim): return k
    return None
print('    radii of the test (mm):', ' '.join('%.2f' % r for r in groups.RADII))
cols = json.load(open(os.path.join(runs, 'columns.json')))['COLS']; DS = cols.index('dskin'); DZ = 6.0
zone = {}; nobj = {}
for f in sorted(glob.glob(os.path.join(runs, 'w*', 'internals.pkl'))):
    d = pickle.load(open(f, 'rb')); w = os.path.basename(os.path.dirname(f))
    for name in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        r = d.get(name)
        if r is None: continue
        geo = r['geo']; zone[(w, name)] = float((geo['d'] >= DZ).sum()*geo['q']**2)
        g = r['o'][:, DS] >= DZ; nobj[(w, name)] = {s: int((g & (r['S'] >= s)).sum()) for s in (-3.0, -1.5, 0.0)}
Zm = float(np.median(list(zone.values()))); nm = {s: float(np.median([v[s] for v in nobj.values()])) for s in (-3.0, -1.5, 0.0)}
print('    median zone |Z| = %.0f mm2; median n(-3) = %.0f, n(-1.5) = %.0f, n(0) = %.0f (152 images)' % (Zm, nm[-3.0], nm[-1.5], nm[0.0]))
print('    k = 3, r = 1 mm, median zone: F < 1 for n <= %d; F <= 1/4 for n <= %d' % (nmax(3, 1.0, Zm, 1.0, True), nmax(3, 1.0, Zm, 0.25, False)))
print('    k = 3, r = 2 mm, median zone: F < 1 for n <= %d; F <= 1/4 for n <= %d' % (nmax(3, 2.0, Zm, 1.0, True), nmax(3, 2.0, Zm, 0.25, False)))
n3 = np.array([v[-3.0] for v in nobj.values()])
print('    images with n(-3) <= that first bound: %d of %d; with n(-3) <= the second: %d' % ((n3 <= nmax(3, 1.0, Zm, 1.0, True)).sum(), len(n3), (n3 <= nmax(3, 1.0, Zm, 0.25, False)).sum()))
print('    n = 91, r = 4 mm, median zone: expected objects in the disc under the uniform law %.2f; smallest k with F < 1: %s; with F <= 1/4: %s'
      % (91*np.pi*16/Zm, kmin(91, 4.0, Zm, 1.0, True), kmin(91, 4.0, Zm, 0.25, False)))
for (w, name), s, need in ((('w11', 'MLO_recent'), -3.0, 1.11), (('w03', 'MLO_recent'), -1.5, 5.11)):
    Z = zone[(w, name)]; n = nobj[(w, name)][s]; r = min(x for x in groups.RADII if x >= need)
    print('    %s %s: |Z| = %.0f mm2, n(%.1f) = %d; three objects need a disc of %.2f mm, the smallest radius of the test that holds it is %.2f mm:'
          % (w, name, Z, s, n, need, r) + ' F(n, 3, r) = %.2f; smallest k with F < 1: %s' % (F(n, 3, r, Z), kmin(n, r, Z, 1.0, True)))

print('\n(3) shift of the score at S = ln 7 for a scale wrong by 5 %: |ln_tail(x*/(1 +- 0.05)) - ln_tail(x*)|, x* the median over images')
txt = open(os.path.join(ROOT, 'work', 'm_cells.txt')).read().split('\n'); hi = []; lo = []
cell = None
for ln in txt:
    m = re.match(r'-- cell octave (\d), L = (\d+)', ln)
    if m: cell = (int(m.group(1)), {8: 0, 15: 1, 30: 2}[int(m.group(2))])
    m = re.match(r'\s*S_c = ln7: x\*\s*:\s*(.*)\(n=', ln)
    if m and cell is not None:
        xs = float(m.group(1).split()[3])
        a = float(abs(particles.ln_tail(xs/1.05, cell)-particles.ln_tail(xs, cell))); b = float(abs(particles.ln_tail(xs/0.95, cell)-particles.ln_tail(xs, cell)))
        hi.append(a); lo.append(b); print('    cell %s: x* = %.3f | scale 5 %% too high: %.3f | 5 %% too low: %.3f' % (cell, xs, a, b)); cell = None
print('    range over the six cells: too high %.2f to %.2f; too low %.2f to %.2f' % (min(hi), max(hi), min(lo), max(lo)))

print('\n(4) Q_NEW: operator %.5f = 1.5/65' % temporal.Q_NEW)
t = open(os.path.join(ROOT, 'work', 'm_time.txt')).read()
for ln in t.split('\n'):
    if ln.strip().startswith(('total: images', 'total reversed')): print('    work/m_time.txt:', ln.strip())
for k, n, what in ((1, 64, 'the lab (0 of 30 forward outside targets, 1 of 34 exchanged)'), (1, 81, 'my count, every tested body a trial (0 of 41 forward called new outside targets, 1 of 40 exchanged)'),
                   (1, 34, 'the lab, exchanged trials alone (1 of 34)'), (1, 40, 'my count, exchanged trials alone (1 of 40)')):
    q = (k+0.5)/(n+1); print('    %s: (k + 1/2)/(n + 1) = %.4f = %.2f x Q_NEW; score with 8 bodies tested: %.2f; non-negative up to %d bodies' % (what, q, q/temporal.Q_NEW, -np.log10(8*q/0.25), int(np.floor(0.25/q))))
from scipy.stats import beta
print('    exact one-sided 95 %% upper limit for 1 event in 64 trials: %.4f; two-sided 90 %% interval: %.4f to %.4f' % (beta.ppf(0.95, 2, 63), beta.ppf(0.05, 1, 64), beta.ppf(0.95, 2, 63)))

print('\n(5) rule `old`: z = dS sqrt(k)/SD_S of the own groups of m_time.txt (e) with j = k and NFA_match <= 1; the rule needs z < %.3f' % temporal.Z_INC)
sec = t[t.index('(e) FRAME RULES'):t.index('(f) NEW-BODY')]
for ln in sec.split('\n'):
    p = ln.split()
    if len(p) > 10 and re.match(r'w\d\d$', p[0]) and '/' in p[8]:
        j, k = (int(v) for v in p[8].split('/'))
        if j == k and float(p[9]) <= 1:
            dS = float(p[10]); print('    %s %s: k = %d, NFA_match = %s, dS = %.2f: z = %.2f with SD_S = 3.9; %.2f with 11.9 | stable %s' % (p[0], p[1], k, p[9], dS, dS*np.sqrt(k)/3.9, dS*np.sqrt(k)/11.9, p[6]))
print('    with SD_S = 11.9 a rise is shown only when dS >= %.1f for k = 3 (%.1f with 3.9)' % (1.645*11.9/np.sqrt(3), 1.645*3.9/np.sqrt(3)))
for ln in sec.split('\n'):
    p = ln.split()
    if len(p) > 10 and re.match(r'w\d\d$', p[0]) and '/' in p[8]:
        j, k = (int(v) for v in p[8].split('/'))
        if j == k: print('    all own groups with j = k: %s %s NFA_match %s dS %s' % (p[0], p[1], p[9], p[10]))
