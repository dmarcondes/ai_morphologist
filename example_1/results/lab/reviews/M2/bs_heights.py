# bs_heights.py k K : edge height h of ALL chains (not stored in the cache) on the subset, recomputed with the operator's own
# functions (detect.field / breast_mask / _fit / anamorphosis at octave 0, then body.first_pass on the cached chain seeds,
# amax as in detect.grains). Process k of K. Checks that the recomputed G* equals the cached one.
# Subset: the 30 images without paint + 20 prior images with paint (evenly spaced in the list of the 59 painted priors,
# women in order, CC before MLO). -> /tmp/M2/bs_h_<k>.pkl
import sys, json, pickle, numpy as np
sys.path.insert(0, 'operators/final')
import detect, body
k, K = int(sys.argv[1]), int(sys.argv[2])
D = pickle.load(open('/tmp/M2/bs_cache.pkl', 'rb'))['data']
keys = sorted(D)
nopaint = [q for q in keys if not D[q]['paint']]
pp = [q for q in sorted(D, key=lambda q: (q[0], q[1].startswith('MLO'))) if q[1].endswith('prior') and D[q]['paint']]
sel = [pp[i] for i in np.round(np.linspace(0, len(pp)-1, 20)).astype(int)]
subset = nopaint+sel
if k == 0: print('nopaint', len(nopaint), 'painted priors', len(pp), 'selected', sel, flush=True)
res = {}
for q in subset[k::K]:
    w, im = q; d = D[q]
    a = np.load(f'data/{w}/{im}.npy'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    r0, r1, c0, c1 = detect.field(a); a = a[r0:r1, c0:c1].astype(np.float32)
    m = detect.breast_mask(a, px); ys, xs = np.nonzero(m); qq = 2**detect.N_OCT
    y0, y1 = detect._fit(ys.min(), ys.max()+1, a.shape[0], qq); x0, x1 = detect._fit(xs.min(), xs.max()+1, a.shape[1], qq)
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    J, S, an = detect.anamorphosis(c, mm, erode=max(4, 30))
    oy, ox = r0+y0, c0+x0
    assert (oy, ox) == tuple(d['off']), (q, (oy, ox), d['off'])
    amax_body = int(np.pi*(detect.BODY_MAX_MM/2/px)**2); amax_chain = int(1.5*amax_body)
    G, Hh = body.first_pass(J, (d['cy']-oy).astype(np.int32), (d['cx']-ox).astype(np.int32), amax_body, amax_chain)
    err = float(np.abs(G.astype(np.float64)-d['G']).max()) if len(G) else 0.0
    res[q] = dict(G=G.astype(np.float64), h=Hh.astype(np.float64), maxdiff=err, sel=q in sel)
    print(w, im, len(G), 'max|G-Gcache| = %.2e' % err, flush=True)
pickle.dump(res, open(f'/tmp/M2/bs_h_{k}.pkl', 'wb'))
