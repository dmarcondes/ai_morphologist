# E_const_delta2.py (evidence referee): is the odds ratio fine/coarse constant in S (the assumption behind one delta)?
# Logistic in_paint ~ 1 + S + coarse + S:coarse (dil 4 px, S < 6) on the table written by E_const_delta.py; delta(S) such that a
# coarse particle of score S is as often in paint as a fine one of score S - delta(S). Also MH OR per band. Reads only; prints.
import numpy as np, statsmodels.api as sm
T = np.load('/tmp/reviewE/constants/delta_table.npz')['T']; WI, II, S, OCT, DIST, HASP = T.T; CO = OCT >= 2
for cut in (6, 9):
    s = S < cut; y = (DIST[s] <= 4).astype(float); X = np.c_[np.ones(s.sum()), S[s], CO[s], S[s]*CO[s]]
    r = sm.GLM(y, X, family=sm.families.Binomial()).fit(); a, b, c, d = r.params; se = r.bse
    print(f'S<{cut}: fine logit = {a:.2f} + {b:.3f} S ; coarse logit = {a+c:.2f} + {b+d:.3f} S ; interaction {d:.3f} (se {se[3]:.3f}, z {d/se[3]:.2f})')
    print('   delta(S) =', '  '.join(f'S={x}: {((a - (a+c)) + (b - (b+d))*x)/b:.2f}' for x in (-2, 0, 2.48, 4, 5)))
B = [-3, -1.5, 0, 1.5, 2.48, 4, 6, 9, 99]; bnd = np.digitize(S, B)-1; inp = DIST <= 4
print('band OR fine/coarse (dil 4) and the delta it implies at slope 0.543:')
for j in range(8):
    m = bnd == j; a = (m & ~CO & inp).sum(); b_ = (m & ~CO & ~inp).sum(); c = (m & CO & inp).sum(); d = (m & CO & ~inp).sum()
    orr = (a*d)/max(b_*c, 1e-9); print(f'   [{B[j]},{B[j+1]}): OR {orr:6.2f}  delta {np.log(orr)/0.543 if c > 0 else np.inf:5.2f}  (coarse in paint {c})')
