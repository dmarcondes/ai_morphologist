"""analysis of part1.pkl -> /tmp/p2/pattern/part1.txt"""
import pickle, numpy as np
rows = pickle.load(open('/tmp/p2/pattern/part1.pkl', 'rb'))
KEYS = ['ringA', 'ringB'] + [f'lat{s:.2f}' for s in (0.10, 0.15, 0.20, 0.30)] + [f'lat2_{s:.2f}' for s in (0.10, 0.15, 0.20, 0.30)]
def q(v): 
    v = np.asarray(v, float); return ' '.join(f'{x:7.2f}' for x in np.percentile(v, [5, 25, 50, 75, 95]))
def gather(sel, kind):
    out = {k: [] for k in KEYS}; out['rho'] = []
    for r in rows:
        if not sel(r): continue
        m = r['kind'] == kind
        for k in KEYS + ['rho']: out[k].extend(r[k][m].tolist())
    return {k: np.array(v) for k, v in out.items()}
groups = [('all', lambda r: True)] + [(s, (lambda s: lambda r: r['sess'] == s)(s)) for s in ('morning', 'noon', 'afternoon')] + \
         [(c.upper(), (lambda c: lambda r: r['cls'] == c)(c)) for c in ('ap', 'at')]
print('ln[p/p_unif] quantiles (5 25 50 75 95%); "core" = share of points with rho < 0.45 (density 0, log = -inf)')
for gname, sel in groups:
    for kind in ('true', 'unif', 'ringA', 'ringB'):
        D = gather(sel, kind); n = len(D['rho'])
        print(f'\n## group={gname} points={kind} n={n} core={np.mean(D["rho"] < 0.45):.3f}')
        for k in KEYS: print(f'  {k:9s} {q(D[k])}   mean(finite)={np.mean(D[k][np.isfinite(D[k])]):7.2f}')
        for ring in ('ringA', 'ringB'):
            for k in KEYS[2:]:
                d = D[k] - D[ring]; d = np.where(np.isnan(d), 0, d)
                fin = np.isfinite(D[k]) & np.isfinite(D[ring])
                print(f'  ln[{k}/{ring}] {q(d[fin])}  mean={np.mean(d[fin]):7.3f}  share lat>ring={np.mean(d[fin] > 0):.3f}')
# headline: expected LLR true vs p_ring-distributed, with a 10% uniform mixture to tame tails
print('\n## Expected ln[p_lat/p_ring] (nats): true held-out box  vs  point drawn from the same p_ring; '
      '"mix" = both densities mixed 0.9 p + 0.1 p_unif')
for gname, sel in groups:
    for ring in ('ringA', 'ringB'):
        T = gather(sel, 'true'); C = gather(sel, ring)
        for k in KEYS[2:]:
            def llr(D, mix):
                a, b = D[k], D[ring]
                if mix: a = np.log(0.9 * np.exp(a) + 0.1); b = np.log(0.9 * np.exp(b) + 0.1)
                ok = np.isfinite(a) & np.isfinite(b); return np.mean(a[ok] - b[ok]), np.median(a[ok] - b[ok])
            t0, tm = llr(T, False); c0, cm = llr(C, False); t1, _ = llr(T, True); c1, _ = llr(C, True)
            print(f'  {gname:9s} {ring} {k:9s} raw: E_true={t0:7.3f} (med {tm:6.3f}) E_ringpts={c0:7.3f} (med {cm:6.3f}) | mix: E_true={t1:6.3f} E_ringpts={c1:6.3f}')
