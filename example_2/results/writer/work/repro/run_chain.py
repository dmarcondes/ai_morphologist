"""REPRO driver: re-run the lab's chain.estimate (copy in code/) on the lab's cache fin2 (read in place) with the flags
of cfg_pl_founder/cfg_final5; compare every E constant with operators/final/model.py PARAMS and cfg_final5.
Then: c measured on the delivered (level-3) objects, and its fixed point.  Writes only to writer/work/repro/out/.
  python3 -B run_chain.py [CACHE]"""
import os, sys, pickle, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'code'))
import lab, hyper, chain
cache = sys.argv[1] if len(sys.argv) > 1 else 'fin2'
TS = {"V": [1.01, 1.03, 1.04, 1.10], "Th": [1.11, 1.07, 1.02, 1.08]}
base = dict(place='founder', obj_group='L', obj_nlaw=None, obj_deconv=1, tail_shape=TS, mines_prior=[1.0, 0.0867],
            layout3=dict(gate='bayes', foreign=0.0))
lines = []
def log(s): print(s, flush=True); lines.append(s)
log('cache %s, base flags %s' % (cache, json.dumps(base)))
cfg = chain.estimate(cache, dict(base), 'r3', None, log)
ref = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/cache/cfg_final5.pkl'), 'rb'))
def flat(d, p=''):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict): out.update(flat(v, p + k + '.'))
        else: out[p + k] = v
    return out
A = flat(cfg); B = flat(ref); md = 0.0
for k in sorted(set(A) | set(B)):
    a = A.get(k); b = B.get(k)
    try: d = float(np.max(np.abs(np.asarray(a, float) - np.asarray(b, float))))
    except Exception: d = 0.0 if a == b else np.inf
    md = max(md, d if np.isfinite(d) else 0); log('  %-22s repro %s | cfg_final5 %s | max|diff| %.3g' % (k, a, b, d))
log('max abs difference of numeric entries vs cfg_final5: %.3g' % md)
pickle.dump(cfg, open(os.path.join(lab.OUT, 'cache', 'cfg_repro_%s.pkl' % cache), 'wb'))
# ---- final run with the re-estimated configuration (the count is printed only to identify the configuration)
res = lab.run(cache, cfg, keep=True); E = lab.errors(res)
log('final run with re-estimated cfg: %s (lab: 90 / 61 / 142)' % lab.triple(E))
# ---- c on the delivered objects (object_level='level3', spacing off, as stage B but with the delivered object level)
def ratio(res, key):
    sc = so = 0.0
    for f in res:
        r = res[f]; sc += (1 / (1 + np.exp(-np.clip(r['cand']['L'], -50, 50)))).sum(); so += (1 / (1 + np.exp(-np.clip(r[key], -50, 50)))).sum()
    return sc, so
sc, so = ratio(res, 'L_sensor')
log('delivered configuration (level-3 objects, spacing on): sum cand posteriors %.2f / sum object posteriors (L_sensor) %.2f = %.4f' % (sc, so, sc / so))
c = float(cfg['unit_c'])
for it in range(6):
    r2 = lab.run(cache, dict(cfg, unit_c=c, spacing_mode='none'), keep=True); sc, so = ratio(r2, 'L_sensor'); c2 = sc / so
    log('fixed point on level-3 objects (spacing off; priors as delivered): assumed %.2f -> measured %.4f' % (c, c2))
    if abs(c2 - c) < 0.005: break
    c = round(c2, 2)
open(os.path.join(lab.OUT, 'tables', 'chain_repro_%s.txt' % cache), 'w').write('\n'.join(lines) + '\n')
