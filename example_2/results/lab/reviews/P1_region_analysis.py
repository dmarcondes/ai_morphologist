"""P1_region_analysis: score region objects against targets (targets used only here).
Writes /tmp/revP/region/tables.md, ranks.npz, union.json, contact sheets.
"""
import sys; sys.dont_write_bytecode = True
import numpy as np, json, os
sys.path.insert(0, '/lab/reviews')
from P1_panel import match
L = '/lab'; O = '/tmp/revP/region/obj'
NOLOG = bool(os.environ.get('NOLOG'))  # post-hoc sensitivity: drop objects whose representative is logY
OUT = '/tmp/revP/region/posthoc_nolog' if NOLOG else '/tmp/revP/region'
os.makedirs(OUT, exist_ok=True)
COLS = 'si pol li cy cx area d sol stab z border seed y0 x0 y1 x1'.split()
ix = {c: i for i, c in enumerate(COLS)}
IDS = os.environ['REGION_IDS'].split(',') if os.environ.get('REGION_IDS') else [f'f{i:04d}' for i in range(1, 218)]
SCORES = ['S', 'S_nested', 'S_multi']
NS = [10, 15, 20, 30, 50]
BINS = [0, 3, 4, 5, 6, 8, 11, 14, 18, 40]
BIG = 10 ** 9


def session(i):
    return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')


def bsize(b):  # mean side length
    return ((b[:, 2] - b[:, 0]) + (b[:, 3] - b[:, 1])) / 2.0


# ---------------- load
F = {}
for fid in IDS:
    k = int(fid[1:]) - 1
    t = np.load(f'{L}/data/{fid}/frame_target.npz')
    o = np.load(f'{O}/{fid}.npz')
    lab = np.load(f'{L}/organiser_runs/round_1/outputs/{fid}.npz')
    pts, found, used = match(t['boxes'], lab['mines'], float(lab['threshold']))
    F[fid] = dict(boxes=t['boxes'], cls=t['classes'].astype(str), o={kk: o[kk] for kk in o.files},
                  lab=pts, labfound=found >= 0, sess=session(k + 1))

# ---------------- oracle scale
ratios = {}
for s in ('morning', 'noon', 'afternoon'):
    r = []
    for fid, f in F.items():
        if f['sess'] != s: continue
        at = np.char.startswith(f['cls'], 'at'); ap = ~at
        if at.any() and ap.any():
            r.append(np.median(bsize(f['boxes'][ap])) / np.median(bsize(f['boxes'][at])))
    ratios[s] = float(np.median(r)) if r else 0.5
for fid, f in F.items():
    at = np.char.startswith(f['cls'], 'at')
    if at.any():
        f['atsize'] = float(np.median(bsize(f['boxes'][at])))
    elif len(f['boxes']):
        f['atsize'] = float(np.median(bsize(f['boxes']))) / ratios[f['sess']]
    else:
        f['atsize'] = np.nan


def ordering(f, score, oracle, nms=False):
    o = f['o']; S = o[score]
    keep = np.ones(len(S), bool)
    if oracle and np.isfinite(f['atsize']):
        d = o['rep'][:, ix['d']]
        keep = (d >= 0.2 * f['atsize']) & (d <= 1.4 * f['atsize'])
    if NOLOG:
        keep &= o['rep'][:, ix['si']] != 4
    idx = np.nonzero(keep)[0]
    idx = idx[np.argsort(-S[idx], kind='stable')]
    if nms:
        idx = nms_list(o['rep'][idx], idx)
    return idx


def nms_list(R, idx, maxn=60, pre=None):
    """suppress an object whose centroid is within 0.5*d_kept+3 of an already-kept point."""
    kept = []; P = [] if pre is None else [tuple(p) for p in pre]
    for r, i in zip(R, idx):
        y, x, d = r[ix['cy']], r[ix['cx']], r[ix['d']]
        ok = True
        for (py, px, pd) in P:
            if (y - py) ** 2 + (x - px) ** 2 < (0.5 * max(d, pd) + 3) ** 2:
                ok = False; break
        if ok:
            kept.append(i); P.append((y, x, d))
            if len(kept) >= maxn: break
    return np.array(kept, int)


def inbox(R, b):
    y, x = R[:, ix['cy']], R[:, ix['cx']]
    return (y >= b[0] - 2) & (y <= b[2] + 2) & (x >= b[1] - 2) & (x <= b[3] + 2)


# ---------------- ranks per target
variants = [(s, orc, False) for s in SCORES for orc in (False, True)] + [('S', False, True), ('S', True, True)]
vname = lambda v: v[0] + (' +oracle' if v[1] else '') + (' NMS' if v[2] else '')
T = dict(fid=[], cls=[], sess=[], half=[], labfound=[], k=[])
RK = {vname(v): [] for v in variants}
BEST = []  # (fid, k, object index of best S-ranked object inside, rank)
for fid, f in F.items():
    b = f['boxes']; R = f['o']['rep']
    for k in range(len(b)):
        T['fid'].append(fid); T['cls'].append(f['cls'][k]); T['sess'].append(f['sess'])
        T['half'].append(bsize(b[k:k + 1])[0] / 2); T['labfound'].append(f['labfound'][k]); T['k'].append(k)
    for v in variants:
        idx = ordering(f, *v)
        rank_of = np.full(len(R), BIG); rank_of[idx] = np.arange(1, len(idx) + 1)
        for k in range(len(b)):
            m = inbox(R, b[k])
            RK[vname(v)].append(rank_of[m].min() if m.any() else BIG)
            if v == ('S', False, False):
                if m.any():
                    j = np.nonzero(m)[0][np.argmin(rank_of[m])]
                    BEST.append((fid, k, j, rank_of[j]))
                else:
                    BEST.append((fid, k, -1, BIG))
T = {k: np.array(v) for k, v in T.items()}
RK = {k: np.array(v) for k, v in RK.items()}
ntg = len(T['fid'])
isat = np.char.startswith(T['cls'], 'at')
lines = []
P = lines.append


def rec(r, mask, N):
    return 100.0 * (r[mask] <= N).mean() if mask.sum() else float('nan')


P(f'# Region-model measurement tables\n\n{ntg} targets, lab missed {int((~T["labfound"]).sum())}.\n')
P(f'Session AP/AT size ratio used for frames without AT box: {json.dumps({k: round(v, 3) for k, v in ratios.items()})}\n')
nobj = [len(f['o']['S']) for f in F.values()]
P(f'Objects per frame after merging: median {int(np.median(nobj))}, range {min(nobj)}-{max(nobj)}.\n')

P('\n## A. Recall@N (% of targets with an object centroid in box+-2 among the top N of the frame)\n')
P('| variant | subset | n | any rank | @10 | @15 | @20 | @30 | @50 |'); P('|---|---|---|---|---|---|---|---|---|')
for v in RK:
    for name, m in [('all', np.ones(ntg, bool)), ('lab-missed', ~T['labfound']), ('lab-found', T['labfound'])]:
        r = RK[v]
        P(f'| {v} | {name} | {m.sum()} | {rec(r, m, BIG - 1):.1f} | ' + ' | '.join(f'{rec(r, m, N):.1f}' for N in NS) + ' |')

P('\n## B. Recall@N by session x class (S and S +oracle); lab-missed count and their recall@20 in brackets\n')
P('| session | class | n | lab missed | S any | S @10 | S @20 | S @50 | S+or @10 | S+or @20 | S+or @50 | missed: S@20 | missed: S+or@20 | missed: S+or@50 |')
P('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for s in ('morning', 'noon', 'afternoon'):
    for c in ('ap_plastic', 'ap_metal', 'at_plastic', 'at_metal'):
        m = (T['sess'] == s) & (T['cls'] == c)
        if not m.any(): continue
        mm = m & ~T['labfound']
        a, o_ = RK['S'], RK['S +oracle']
        P(f'| {s} | {c} | {m.sum()} | {mm.sum()} | {rec(a, m, BIG - 1):.0f} | {rec(a, m, 10):.0f} | {rec(a, m, 20):.0f} | {rec(a, m, 50):.0f} | '
          f'{rec(o_, m, 10):.0f} | {rec(o_, m, 20):.0f} | {rec(o_, m, 50):.0f} | {rec(a, mm, 20):.0f} | {rec(o_, mm, 20):.0f} | {rec(o_, mm, 50):.0f} |')

P('\n## C. Recall by box half-size (px) -- S and S +oracle; "any" = some kept object in the box\n')
P('| half-size | n | lab missed | lab recall | S any | S @20 | S @50 | S+or @20 | S+or @50 | missed: S+or @20 |'); P('|---|---|---|---|---|---|---|---|---|---|')
for lo, hi in zip(BINS[:-1], BINS[1:]):
    m = (T['half'] >= lo) & (T['half'] < hi)
    mm = m & ~T['labfound']
    P(f'| {lo}-{hi} | {m.sum()} | {mm.sum()} | {100 * T["labfound"][m].mean():.0f} | {rec(RK["S"], m, BIG - 1):.0f} | {rec(RK["S"], m, 20):.0f} | {rec(RK["S"], m, 50):.0f} | '
      f'{rec(RK["S +oracle"], m, 20):.0f} | {rec(RK["S +oracle"], m, 50):.0f} | {rec(RK["S +oracle"], mm, 20):.0f} |')

# rank distribution of lab-missed targets
P('\n## D. Rank of lab-missed vs lab-found targets (median rank among those with an object; S +oracle NMS)\n')
for v in ('S', 'S +oracle', 'S +oracle NMS', 'S_nested +oracle'):
    r = RK[v]
    for name, m in [('lab-missed', ~T['labfound']), ('lab-found', T['labfound'])]:
        rr = r[m]; rr = rr[rr < BIG]
        P(f'- {v}, {name}: {len(rr)}/{m.sum()} have an object (within the list), median rank {np.median(rr) if len(rr) else float("nan"):.0f}, '
          f'quartiles {np.percentile(rr, 25):.0f}/{np.percentile(rr, 75):.0f}' if len(rr) else f'- {v}, {name}: none')

# ---------------- union with lab
P('\n## E. Union: lab answer + top-K region objects not near a lab point (point NMS 0.5*d+3 px), counted with match()\n')
P('| added from | K | AP missed | AT missed | total missed | false answers | answers |'); P('|---|---|---|---|---|---|---|')
union = {}


def union_eval(score, oracle, K):
    apm = atm = fa = na = 0
    for fid, f in F.items():
        lab = f['lab']
        R = f['o']['rep']
        idx = ordering(f, score, oracle)
        pre = [(p[0], p[1], 0.0) for p in lab]
        add = nms_list(R[idx], idx, maxn=K, pre=pre) if K > 0 else np.zeros(0, int)
        # lab points keep their order and come first; added points after (rank order)
        if len(lab):
            o = np.argsort(-lab[:, 2], kind='stable'); sc_lab = 1000.0 + (len(lab) - np.argsort(o)).astype(float)
            pts = np.c_[lab[:, :2], sc_lab]
        else:
            pts = np.zeros((0, 3))
        if len(add):
            pts = np.r_[pts, np.c_[R[add][:, [ix['cy'], ix['cx']]], 1.0 - 0.01 * np.arange(len(add))]]
        if len(pts) == 0:
            found = -np.ones(len(f['boxes']), int); used = np.zeros(0, bool)
        else:
            _, found, used = match(f['boxes'], pts, 0.0)
        at = np.char.startswith(f['cls'], 'at')
        apm += int(((found < 0) & ~at).sum()); atm += int(((found < 0) & at).sum())
        fa += int((~used).sum()); na += len(pts)
    return apm, atm, fa, na


for score in ('S', 'S_nested'):
    for oracle in (False, True):
        for K in ((0, 1, 2, 3, 5) if (score, oracle) == ('S', False) else (1, 2, 3, 5)):
            r = union_eval(score, oracle, K)
            nm = 'lab only' if K == 0 else score + (' +oracle' if oracle else '')
            union[f'{nm}|{K}'] = r
            P(f'| {nm} | {K} | {r[0]} | {r[1]} | {r[0] + r[1]} | {r[2]} | {r[3]} |')
json.dump(union, open(f'{OUT}/union.json', 'w'), indent=1)

# attributes of hits vs top non-targets
P('\n## F. Attributes of top-20 (S) objects: target vs non-target\n')
att = dict(tgt=[], non=[])
for fid, f in F.items():
    R = f['o']['rep']; idx = ordering(f, 'S', False)[:20]
    for i in idx:
        hit = any(inbox(R[i:i + 1], b)[0] for b in f['boxes'])
        att['tgt' if hit else 'non'].append([R[i, ix['z']], R[i, ix['sol']], R[i, ix['stab']], R[i, ix['d']], f['o']['depth'][i], f['o']['npairs'][i], R[i, ix['border']]])
P('| group | n | median z | median solidity | median stab | median d | mean depth | mean npairs | border frac |'); P('|---|---|---|---|---|---|---|---|---|')
for g in ('tgt', 'non'):
    a = np.array(att[g])
    P(f'| {g} | {len(a)} | {np.median(a[:, 0]):.2f} | {np.median(a[:, 1]):.2f} | {np.median(a[:, 2]):.2f} | {np.median(a[:, 3]):.1f} | {a[:, 4].mean():.2f} | {a[:, 5].mean():.2f} | {a[:, 6].mean():.2f} |')

# chance level: N points uniform in the frame
P('\n## G. Chance level: expected recall@N for N uniformly random points (box enlarged by 2 px)\n')
a = []
for fid, f in F.items():
    for b in f['boxes']:
        a.append((b[2] - b[0] + 5) * (b[3] - b[1] + 5) / (512 * 640))
a = np.array(a)
P('| subset | ' + ' | '.join(f'@{N}' for N in NS) + ' |'); P('|---|' + '---|' * len(NS))
for name, m in [('all', np.ones(ntg, bool)), ('lab-missed', ~T['labfound'])]:
    P(f'| {name} | ' + ' | '.join(f'{100 * (1 - (1 - a[m]) ** N).mean():.1f}' for N in NS) + ' |')
open(f'{OUT}/tables.md', 'w').write('\n'.join(lines) + '\n')
np.savez(f'{OUT}/ranks.npz', **{k: v for k, v in T.items()}, **{('rank_' + k).replace(' ', '_').replace('+', ''): v for k, v in RK.items()})
print('\n'.join(lines))

# ---------------- contact sheets
if NOLOG: sys.exit(0)
sys.path.insert(0, L + '/reviews')
from P1_region_extract import scalars, QT
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ndi
_cache = {}


def mask_of(fid, r):
    key = fid
    if key not in _cache:
        _cache.clear(); _cache[key] = scalars(np.load(f'{L}/data/{fid}/rgb.npy'))
    f = _cache[key][int(r[ix['si']])] * r[ix['pol']]
    t = np.quantile(f, 1 - QT)[int(r[ix['li']])]
    lab, _ = ndi.label(f >= t)
    l = lab.ravel()[int(r[ix['seed']])]
    return lab == l


def sheet(items, path, title):
    n = len(items); nc = 10; nr = int(np.ceil(n / nc))
    fig, axs = plt.subplots(nr, nc, figsize=(nc * 1.9, nr * 2.1))
    for a in axs.ravel(): a.axis('off')
    for a, (fid, cy, cx, r, txt, box) in zip(axs.ravel(), items):
        rgb = np.load(f'{L}/data/{fid}/rgb.npy')
        half = 24 if r is None else max(24, int(0.9 * r[ix['d']]))
        y0, x0 = int(round(cy)) - half, int(round(cx)) - half
        pad = np.pad(rgb, ((half * 2, half * 2), (half * 2, half * 2), (0, 0)))
        crop = pad[y0 + 2 * half:y0 + 4 * half, x0 + 2 * half:x0 + 4 * half]
        a.imshow(crop, extent=(x0 - .5, x0 + 2 * half - .5, y0 + 2 * half - .5, y0 - .5), interpolation='nearest')
        if r is not None:
            m = mask_of(fid, r)
            a.contour(np.arange(rgb.shape[1]), np.arange(rgb.shape[0]), m.astype(float), [0.5], colors='r', linewidths=0.8)
        if box is not None:
            a.plot([box[1], box[3], box[3], box[1], box[1]], [box[0], box[0], box[2], box[2], box[0]], 'y--', lw=0.6)
        a.set_xlim(x0 - .5, x0 + 2 * half - .5); a.set_ylim(y0 + 2 * half - .5, y0 - .5)
        a.set_title(txt, fontsize=6)
    fig.suptitle(title, fontsize=9); fig.tight_layout()
    fig.savefig(path, dpi=110); plt.close(fig)


# top non-targets: global by S (z is normalised by the frame's robust spread)
allc = []
for fid, f in F.items():
    R = f['o']['rep']; S = f['o']['S']
    idx = np.argsort(-S)[:40]
    for rk, i in enumerate(idx):
        if not any(inbox(R[i:i + 1], b)[0] for b in f['boxes']):
            allc.append((S[i], fid, i, rk + 1))
allc.sort(key=lambda t: -t[0])
top = allc[:60]
from collections import Counter
P2 = Counter(t[1] for t in top)
print('top-60 non-target frames:', P2.most_common(10))
items = []
for s, fid, i, rk in top:
    r = F[fid]['o']['rep'][i]; nm = COLS
    items.append((fid, r[ix['cy']], r[ix['cx']], r, f'{fid} r{rk} S{s:.1f}\n{["Y","W0","W1","W2","logY"][int(r[ix["si"]])]}{"+" if r[ix["pol"]] > 0 else "-"} d{r[ix["d"]]:.0f} z{r[ix["z"]]:.1f}', None))
sortedfids = sorted(items, key=lambda t: t[0])
sheet(sortedfids, f'{OUT}/top_nontargets.png', 'Top-60 S-scored objects matching no target box (red: component outline; r = rank in frame)')

# lab-missed targets with their best region
mi = np.nonzero(~T['labfound'])[0]
sel = mi[np.linspace(0, len(mi) - 1, 60).round().astype(int)]
items = []
for t in sel:
    fid, k, j, rk = BEST[t]
    b = F[fid]['boxes'][k]; cy, cx = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    r = F[fid]['o']['rep'][j] if j >= 0 else None
    oc = RK['S +oracle'][t]
    txt = f'{fid} {T["cls"][t]}\n' + (f'S rank {rk}, +or {oc if oc < BIG else "-"}' if j >= 0 else 'none')
    items.append((fid, cy, cx, r, txt, b))
sheet(items, f'{OUT}/missed_targets_regions.png', '60 lab-missed targets (yellow box) with best-ranked (S) region inside (red) or none')
open(f'{OUT}/tables.md', 'a').write(f'\nTop-60 non-target sheet frame counts: {P2.most_common(15)}\n')
