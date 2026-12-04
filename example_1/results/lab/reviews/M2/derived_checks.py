# derived_checks.py : small recomputations from lab log files (read-only) used in number_check.md.
# Run: PYTHONDONTWRITEBYTECODE=1 python -I reviews/M2/derived_checks.py  (from anywhere)
import re, numpy as np
L = '/lab/work/r2/'
# k7_nipple.txt: moved distance between deepest and prominent nipple estimates; prominence
mv = []; pr = []; names = []
for ln in open(L+'k7_nipple.txt'):
    m = re.search(r'^(w\d+ \S+).*prominence\s+([\d.]+) mm\s+moved\s+([\d.]+) mm', ln)
    if m: names.append(m.group(1)); pr.append(float(m.group(2))); mv.append(float(m.group(3)))
mv = np.array(mv); pr = np.array(pr)
print('k7_nipple: n', len(mv), 'median moved %.2f' % np.median(mv), '| >5 mm', (mv > 5).sum(), '| >10 mm', (mv > 10).sum(),
      '| >20 mm', (mv > 20).sum(), '| prominence <5 mm', [names[i] for i in np.nonzero(pr < 5)[0]])
print('   moved >10 mm:', [(names[i], mv[i]) for i in np.nonzero(mv > 10)[0]])
# k22_qnew: n_tested 8 with Q_NEW doubled
q = 1.5/65
print('w18 score at n=8: %.3f; with Q_NEW doubled: %.3f' % (-np.log10(8*q/0.25), -np.log10(8*2*q/0.25)))
# registration: ratio of nominal eps to observed foreign rate (k10_measure_x1.txt)
for eps, rate in [(1, 0.0910), (0.1, 0.0185), (0.01, 0.0025), (0.001, 0.0004)]:
    print('eps', eps, 'nominal/observed %.1f' % (eps/rate))
# N_T
print('N_T = (2*15/2)^2 * 41 =', (2*15/2)**2*41)
# exponential understatement at ln G(10) (k24_loo_x1.txt fine cells)
for v in (-7.98, -8.79, -9.23, -9.08, -8.54, -9.21):
    print('ln G(10) %.2f -> factor over exp(-10): %.1f' % (v, np.exp(v+10)))
# distance w34 CC false region to the lesion's CC group
print('w34 CC distance px %.0f' % np.hypot(2069-1767, 1566-1648))
print('exp(1.38) = %.2f; exp(q90 dk 0.31, dr 0.82, da 1.78) = %.2f %.2f %.2f' % (np.exp(1.38), np.exp(.31), np.exp(.82), np.exp(1.78)))
