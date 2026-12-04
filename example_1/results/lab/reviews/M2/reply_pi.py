# Reviewer M, reply 1: chance-registration share pi as a function of the registration NFA,
# from the lab's own file work/r2/k10_reg_x1.pkl (own NFA per recent image; NFA on the priors of the 37 other women).
# pi(x) = P(chance registration | own pair registers at NFA <= x) = p0 * F_foreign(x) / F_own(x)
# p0 = share of own pairs that behave as foreign ones (Storey estimate at x0, capped at 1).
import pickle, numpy as np
d = pickle.load(open('/lab/work/r2/k10_reg_x1.pkl', 'rb'))
own = np.array([v['nfa'] for v in d.values()])
foreign = np.concatenate([np.asarray(v['chance']) for v in d.values()])
print('own pairs', len(own), 'foreign pairs', len(foreign))
def F(a, x): return np.mean(a <= x)
print('p0 (Storey) at x0: ', {x0: round((1 - F(own, x0)) / (1 - F(foreign, x0)), 3) for x0 in (1, 3, 10, 30)})
print('%8s %10s %10s %8s %8s %8s | pi with p0=1, p0=Storey(1), p0=Storey(10)' % ('x', 'n_own<=x', 'n_for<=x', 'F_own', 'F_for', 'ratio'))
p1 = min(1, (1 - F(own, 1)) / (1 - F(foreign, 1))); p10 = min(1, (1 - F(own, 10)) / (1 - F(foreign, 10)))
for x in (1, 0.5, 0.1, 0.05, 0.042, 0.01, 0.0084, 1e-3, 1.3e-4, 1e-5, 2.2e-8, 3.6e-10):
    fo, ff = F(own, x), F(foreign, x)
    r = ff / fo if fo > 0 else float('nan')
    print('%8.2g %10d %10d %8.3f %8.4f %8.3f | %.3f %.3f %.3f' % (x, (own <= x).sum(), (foreign <= x).sum(), fo, ff, r, r, p1 * r, p10 * r))
# local version: share of chance among own pairs with NFA in a decade
print('by decade of NFA: own count, expected chance count (p0=Storey(1)) = p0 * 76 * foreign share')
edges = [0, 1e-6, 1e-4, 1e-3, 1e-2, 1e-1, 1]
for a, b in zip(edges[:-1], edges[1:]):
    no = ((own > a) & (own <= b)).sum(); sf = np.mean((foreign > a) & (foreign <= b))
    print('  (%g, %g]: own %d, foreign share %.4f (n %d), expected chance %.2f -> local pi %.2f' % (a, b, no, sf, ((foreign > a) & (foreign <= b)).sum(), p1 * 76 * sf, min(1, p1 * 76 * sf / no) if no else float('nan')))
# smallest foreign NFAs
print('ten smallest foreign NFAs:', np.sort(foreign)[:10])
for k, v in d.items():
    if k[0] in ('w09', 'w25', 'w38', 'w18', 'w08', 'w34', 'w28', 'w12', 'w13'):
        print(k, 'own NFA %.3g' % v['nfa'])
