# Referee re-estimation of box-derived constants (items 1, 2, 3, 6, 8). Reads data/ only.
import numpy as np, json, os, sys
L = '/lab'
out = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.append(s)

rows = []
for i in range(1, 218):
    fid = 'f%04d' % i
    z = np.load(f'{L}/data/{fid}/frame_target.npz'); meta = json.load(open(f'{L}/data/{fid}/frame.json'))
    b = z['boxes'].astype(float); c = np.array([str(x) for x in z['classes']])
    rows.append((fid, meta['time_of_day'], b, c))

# ---- item 1: counts
P('## item 1: boxes per frame')
tab = []
for fid, tod, b, c in rows:
    at = np.sum(np.char.startswith(c, 'at')); ap = np.sum(np.char.startswith(c, 'ap'))
    tab.append((fid, tod, len(c), at, ap, np.sum(c == 'at_plastic'), np.sum(c == 'at_metal'), np.sum(c == 'ap_plastic'), np.sum(c == 'ap_metal')))
T = np.array([t[2:] for t in tab]); tods = np.array([t[1] for t in tab])
P('total boxes', T[:, 0].sum(), 'AT', T[:, 1].sum(), 'AP', T[:, 2].sum())
P('max boxes/frame', T[:, 0].max(), 'max AT', T[:, 1].max(), 'max AP', T[:, 2].max(),
  'max atp', T[:, 3].max(), 'max atm', T[:, 4].max(), 'max app', T[:, 5].max(), 'max apm', T[:, 6].max())
P('frames with > 12 AT boxes:', [t[0] for t in tab if t[3] > 12], ' > 9 AP boxes:', [t[0] for t in tab if t[4] > 9])
P('frames with > 10 AT plastic:', [t[0] for t in tab if t[5] > 10], ' >2 AT metal:', [(t[0], t[6]) for t in tab if t[6] > 2],
  ' >6 AP plastic:', [(t[0], t[7]) for t in tab if t[7] > 6], ' >3 AP metal:', [(t[0], t[8]) for t in tab if t[8] > 3])
o = np.argsort(-T[:, 0], kind='stable')[:12]
P('top frames: id tod n AT AP atp atm app apm')
for k in o: P(' ', *tab[k])
for s in ['morning', 'noon', 'afternoon']:
    m = tods == s
    P(f'session {s}: frames {m.sum()}, boxes/frame mean {T[m,0].mean():.1f} median {np.median(T[m,0]):.0f} max {T[m,0].max()};'
      f' AT/frame mean {T[m,1].mean():.1f} max {T[m,1].max()}; AP/frame mean {T[m,2].mean():.1f} max {T[m,2].max()};'
      f' max atp {T[m,3].max()} atm {T[m,4].max()} app {T[m,5].max()} apm {T[m,6].max()}')
h = np.bincount(T[:, 0]); P('histogram of boxes/frame (n: frames):', {k: int(v) for k, v in enumerate(h) if v})

# ---- item 2: radii
P('\n## item 2: box half-sizes (h, w = y1-y0+1, x1-x0+1)')
allr = {}
for fid, tod, b, c in rows:
    hh = b[:, 2] - b[:, 0] + 1; ww = b[:, 3] - b[:, 1] + 1
    for k in range(len(c)):
        allr.setdefault(c[k], []).append(((hh[k] + ww[k]) / 4, max(hh[k], ww[k]) / 2, min(hh[k], ww[k]) / 2))
qs = [0, 1, 5, 50, 95, 99, 100]
for nm, idx in [('(h+w)/4', 0), ('max side/2', 1), ('min side/2', 2)]:
    P(f'-- {nm}: percentiles {qs}')
    tot_out = 0; tot = 0
    for cl in ['at_plastic', 'at_metal', 'ap_plastic', 'ap_metal', 'ALL']:
        a = np.array([x[idx] for v in (allr.values() if cl == 'ALL' else [allr[cl]]) for x in v])
        lo = np.mean(a < 2); hi = np.mean(a > 29.1)
        P(f'  {cl:10s} n={len(a):4d} ' + ' '.join('%.1f' % x for x in np.percentile(a, qs)) + f'  frac<2 {lo:.4f} frac>29.1 {hi:.4f} outside {lo+hi:.4f}')
    # also: fraction outside the band coverage given ring grid (largest band 14.9-29.1)

# ---- item 3: band width
P('\n## item 3: within-frame size spread')
radii = np.round(2.0 * 1.25 ** np.arange(13), 2); bands = [(0, 3), (3, 6), (6, 9), (9, 13)]
P('radii', radii.tolist())
P('band spans (max/min radius):', [(radii[a], radii[b - 1], round(radii[b - 1] / radii[a], 2)) for a, b in bands])
P('band coverage incl. half-step margins (r_a/1.118 .. r_{b-1}*1.118):', [(round(radii[a] / 1.118, 2), round(radii[b - 1] * 1.118, 2), round(radii[b - 1] / radii[a] * 1.25, 2)) for a, b in bands])
rat = []; cv = []; apat = []; apat_min = []; apat_max = []; ratall = []; at_rel = []; ap_rel = []
for fid, tod, b, c in rows:
    hh = b[:, 2] - b[:, 0] + 1; ww = b[:, 3] - b[:, 1] + 1; s = np.sqrt(hh * ww)
    at = np.char.startswith(c, 'at'); ap = ~at
    # exclude border-touching boxes for size statistics as a variant
    if at.sum() >= 1:
        mat = np.median(s[at]); at_rel += list(s[at] / mat)
        if ap.sum(): ap_rel += list(s[ap] / mat)
    if at.sum() >= 2:
        rat.append(s[at].max() / s[at].min()); cv.append(s[at].std(ddof=1) / s[at].mean())
    if at.sum() >= 1 and ap.sum() >= 1:
        apat.append(np.median(s[ap]) / np.median(s[at]))
        apat_min.append(s[ap].min() / np.median(s[at])); apat_max.append(s[ap].max() / np.median(s[at]))
    if len(s) >= 2: ratall.append(s.max() / s.min())
rat = np.array(rat); cv = np.array(cv); apat = np.array(apat); at_rel = np.array(at_rel); ap_rel = np.array(ap_rel)
q = [0, 5, 25, 50, 75, 95, 100]
P('AT max/min per frame (frames with >=2 AT) pct', q, np.round(np.percentile(rat, q), 2).tolist())
P('AT CV per frame pct', q, np.round(np.percentile(cv, q), 3).tolist())
P('AT box / frame median AT, pct 2,10,50,90,98:', np.round(np.percentile(at_rel, [2, 10, 50, 90, 98]), 2).tolist(), ' frac outside [0.8,1.2]:', round(float(np.mean((at_rel < 0.8) | (at_rel > 1.2))), 3))
P('AP box / frame median AT, pct 0,2,10,50,90,98,100:', np.round(np.percentile(ap_rel, [0, 2, 10, 50, 90, 98, 100]), 2).tolist(), ' frac outside [0.25,0.7]:', round(float(np.mean((ap_rel < 0.25) | (ap_rel > 0.7))), 3))
P('per-frame median AP / median AT pct', q, np.round(np.percentile(apat, q), 2).tolist())
P('all-box max/min per frame pct', q, np.round(np.percentile(ratall, q), 2).tolist())
P('frames whose all-box max/min exceeds one band span 1.95 (=1.25^3):', int(np.sum(np.array(ratall) > 1.25 ** 3)), 'of', len(ratall))
P('frames whose AT max/min exceeds 1.95:', int(np.sum(rat > 1.25 ** 3)), 'of', len(rat), '; exceeds 1.6:', int(np.sum(rat > 1.6)))

# ---- item 6: registration window
P('\n## item 6: evidence window h per band')
for j, (a, b) in enumerate(bands):
    rm = radii[(a + b) // 2]; hwin = max(1, int(round(rm / 3)))
    P(f' band {j}: radii {radii[a]}-{radii[b-1]}, middle radius radii[{(a+b)//2}]={rm}, h={hwin} -> window {2*hwin+1}x{2*hwin+1}, Chebyshev reach {hwin} px, diagonal {hwin*np.sqrt(2):.1f} px')

# ---- item 8: nearest neighbour
P('\n## item 8: nearest-neighbour distance between box centres / frame median AT size')
nn_all = []; nn6 = []; nn_frame_min = []
for fid, tod, b, c in rows:
    if len(c) < 2: continue
    at = np.char.startswith(c, 'at')
    if not at.any(): continue
    hh = b[:, 2] - b[:, 0] + 1; ww = b[:, 3] - b[:, 1] + 1; s = np.sqrt(hh * ww); mat = np.median(s[at])
    cy = (b[:, 0] + b[:, 2]) / 2; cx = (b[:, 1] + b[:, 3]) / 2
    d = np.hypot(cy[:, None] - cy[None], cx[:, None] - cx[None]); np.fill_diagonal(d, np.inf)
    nn = d.min(1) / mat; nn_all += list(nn); nn_frame_min.append((nn.min(), fid))
    if len(c) >= 6: nn6 += list(nn)
for nm, a in [('frames >=6 boxes', nn6), ('all frames >=2 boxes', nn_all)]:
    a = np.array(a); P(f' {nm}: n={len(a)} pct 0,1,10,50,90,100 =', np.round(np.percentile(a, [0, 1, 10, 50, 90, 100]), 2).tolist())
nn_frame_min.sort(); P(' smallest per-frame minima:', [(round(x, 2), f) for x, f in nn_frame_min[:6]])
open('/tmp/revE_const/boxes.txt', 'w').write('\n'.join(out))

# ---- item 3 supplement: do the AT boxes of a frame fall into one band? (band of the box half-size (h+w)/4,
# assigned as model.py assigns candidates: np.digitize(r, lower radii of the bands) - 1)
P('\n## item 3 supplement: bands occupied by the AT / AP boxes of a frame (box half-size (h+w)/4 as radius)')
lower = [radii[a] for a, _ in bands]; nb_at = []; same = 0; tot = 0
for fid, tod, b, c in rows:
    r = ((b[:, 2] - b[:, 0] + 1) + (b[:, 3] - b[:, 1] + 1)) / 4; bd = np.clip(np.digitize(r, lower) - 1, 0, 3)
    at = np.char.startswith(c, 'at'); ap = ~at
    if at.sum() >= 2: nb_at.append(len(set(bd[at].tolist())))
    if at.any() and ap.any():
        tot += 1; same += len(set(bd[at].tolist()) & set(bd[ap].tolist())) > 0
nb_at = np.array(nb_at)
P(f' frames with >=2 AT boxes: {len(nb_at)}; AT boxes in 1 band: {np.sum(nb_at==1)}, 2 bands: {np.sum(nb_at==2)}, 3 bands: {np.sum(nb_at==3)}')
P(f' frames with AT and AP boxes: {tot}; frames where some AP box shares a band with some AT box: {same}')
open('/tmp/revE_const/boxes.txt', 'w').write('\n'.join(out))
