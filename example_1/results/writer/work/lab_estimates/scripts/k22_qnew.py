# k22_qnew.py : K22 for Q_NEW (false-new rate of a body >= A_NEW under strict registration; temporal.Q_NEW = (k + 1/2)/(n + 1), k = 1 of n = 64,
# counts of work/r2/k10_new_b3.txt at the K10 entry) and the range of the K10 region score -log10(n_tested Q_NEW/(E_NEW/2)) it implies.
import math
from scipy.stats import beta
k, n, E = 1, 64, 0.5
q = (k+.5)/(n+1); cp = (beta.ppf(.05, k, n-k+1), beta.ppf(.95, k+1, n-k)); jf = (beta.ppf(.05, k+.5, n-k+.5), beta.ppf(.95, k+.5, n-k+.5))
print(f'Q_NEW = ({k} + 1/2)/({n} + 1) = {q:.4f}; 90 % Clopper-Pearson {cp[0]:.4f} - {cp[1]:.4f}; 90 % Jeffreys {jf[0]:.4f} - {jf[1]:.4f}')
for nt in (1, 2, 4, 8, 10, 16):
    s = [-math.log10(nt*v/(E/2)) for v in (q, cp[0], cp[1], jf[0], jf[1])]
    print(f'  n_tested {nt:2d}: score {s[0]:+.2f}; over Clopper-Pearson {s[2]:+.2f} .. {s[1]:+.2f}; over Jeffreys {s[4]:+.2f} .. {s[3]:+.2f}')
print(f'answered (score >= 0) iff n_tested * Q_NEW <= {E/2}: at the estimate n_tested <= {int(E/2/q)}; at the upper Clopper-Pearson bound n_tested <= {int(E/2/cp[1])}')
