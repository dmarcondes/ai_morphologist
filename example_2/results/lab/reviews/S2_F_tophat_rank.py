# S2_F part 1, analysis: rank of the small boxes among the frame's top-hat dots vs the operator's own rank
# read-only on the lab; reads /tmp/S2/F/th/*.npz, writes /tmp/S2/F/tophat_*.tsv, tophat_tables.md
import os, sys, numpy as np
ROOT = '/lab'
sys.path.insert(0, ROOT + '/reviews'); sys.path.insert(0, ROOT + '/work/r2/layout')
from S1_C_common import match, box_dist
import layout_tools as lt
OUT = '/tmp/S2/F'; H, W = 512, 640
SC = [1, 2, 3, 4, 6]; HSMAX = 8.0
IDS = ['f%04d' % i for i in range(1, 218)]
rng = np.random.default_rng(7)
def session(fid):
    i = int(fid[1:]); return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')
SES = ['morning', 'noon', 'afternoon']

def scales_for(hs):
    S = [s for s in SC if 0.3 * hs <= s <= 1.0 * hs]
    return S if S else [min(SC, key=lambda s: abs(s - 0.65 * hs))]

def box_rank(D, bgv, box, excl_boxes, hs):
    """D: dots dict; returns best (rank, pol, scale, value) over admissible scales and both polarities.
    bg dots = dots farther than 2 px from every box in excl_boxes."""
    best = None
    for p in 'WB':
        for s in scales_for(hs):
            d = D[f'{p}{s}']
            din = box_dist(d[:, :2], box[None])[:, 0] <= 2
            v = d[din, 2].max() if din.any() else 0.0
            bg = d[box_dist(d[:, :2], excl_boxes).min(1) > 2, 2] if len(excl_boxes) else d[:, 2]
            rk = 1 + int((bg > v).sum())
            if best is None or rk < best[0]: best = (rk, p, s, float(v))
    return best

def op_rank(m, box, excl_boxes):
    on = box_dist(m[:, :2], box[None])[:, 0] <= 2
    b = m[on, 2].max() if on.any() else -np.inf
    bg = box_dist(m[:, :2], excl_boxes).min(1) > 2
    return 1 + int((m[bg, 2] > b).sum()), float(b)

# pass 1: load everything
FR = {}
pool = {s: [] for s in SES}
for fid in IDS:
    t = np.load(f'{ROOT}/data/{fid}/frame_target.npz')
    boxes = t['boxes'].astype(float).reshape(-1, 4); cls = np.array(t['classes']).astype(str)
    o = np.load(f'{ROOT}/organiser_runs/round_2/outputs/{fid}.npz')
    m = o['mines'].reshape(-1, 3).astype(float); thr = float(o['threshold'])
    ans = m[m[:, 2] >= thr]; _, pt = match(ans[:, :2], ans[:, 2], boxes)
    hs = np.sqrt((boxes[:, 2] - boxes[:, 0] + 1) * (boxes[:, 3] - boxes[:, 1] + 1)) / 2 if len(boxes) else np.zeros(0)
    FR[fid] = dict(boxes=boxes, cls=cls, m=m, pt=pt, hs=hs)
    pool[session(fid)] += list(hs[hs < HSMAX])

rows = []; nul = []
for fid in IDS:
    F = FR[fid]; boxes, cls, m, pt, hs = F['boxes'], F['cls'], F['m'], F['pt'], F['hs']
    Dz = np.load(f'{OUT}/th/{fid}.npz'); D = {k: Dz[k] for k in Dz.files}
    F['bg'] = {k: (D[k][box_dist(D[k][:, :2], boxes).min(1) > 2, 2] if len(boxes) else D[k][:, 2]) for k in D}
    bs = lt.box_sites(fid) if len(boxes) else []
    for j in np.where(hs < HSMAX)[0]:
        rk, p, s, v = box_rank(D, None, boxes[j], boxes, hs[j])
        ork, ob = op_rank(m, boxes[j], boxes)
        rows.append(dict(frame=fid, session=session(fid), site=lt.site_label(int(bs[j])) if bs[j] >= 0 else 'NO_SITE',
                         cls=cls[j], hs=hs[j], found=int(pt[j] >= 0), op_best=ob, op_rank=ork, th_rank=rk, pol=p, scale=s, val=v))
    # null boxes: 2 per frame, size from the same frame's small boxes if any, else the session pool
    src = hs[hs < HSMAX] if (hs < HSMAX).any() else np.array(pool[session(fid)])
    bm = np.zeros((H, W), bool)
    for b in boxes.astype(int): bm[max(0, b[0] - 3):b[2] + 4, max(0, b[1] - 3):b[3] + 4] = True
    got = 0
    for _ in range(200):
        if got == 2: break
        h = float(rng.choice(src)); side = max(1, int(round(2 * h)))
        y0 = int(rng.integers(0, H - side)); x0 = int(rng.integers(0, W - side))
        if bm[max(0, y0 - 3):y0 + side + 3, max(0, x0 - 3):x0 + side + 3].any(): continue
        nb = np.array([y0, x0, y0 + side - 1, x0 + side - 1], float)
        ex = np.vstack([boxes, nb[None]]) if len(boxes) else nb[None]
        rk, p, s, v = box_rank(D, None, nb, ex, h)
        ork, ob = op_rank(m, nb, ex)
        nul.append(dict(frame=fid, session=session(fid), hs=h, th_rank=rk, op_rank=ork, op_best=ob, pol=p, scale=s, val=v))
        got += 1
    F['D'] = None
idx = rng.choice(len(nul), size=min(300, len(nul)), replace=False); nul = [nul[i] for i in sorted(idx)]

# mean number of background dots per frame of the session above value v at (pol, scale)
def bg_per_frame(ses, p, s, v):
    fr = [f for f in IDS if session(f) == ses]
    return float(np.mean([(FR[f]['bg'][f'{p}{s}'] > v).sum() for f in fr]))

for r in rows:
    if not r['found']: r['bg_per_frame_session'] = bg_per_frame(r['session'], r['pol'], r['scale'], r['val'])

cols = ['frame', 'session', 'site', 'cls', 'hs', 'found', 'op_best', 'op_rank', 'th_rank', 'pol', 'scale', 'val']
def wr(fn, L, cols):
    with open(fn, 'w') as f:
        f.write('\t'.join(cols) + '\n')
        for e in L: f.write('\t'.join(f'{e[c]:.3f}' if isinstance(e[c], float) else str(e[c]) for c in cols) + '\n')
wr(f'{OUT}/tophat_small_boxes_all.tsv', rows, cols)
wr(f'{OUT}/tophat_missed_small.tsv', [r for r in rows if not r['found']],
   ['frame', 'site', 'cls', 'hs', 'op_best', 'op_rank', 'th_rank', 'pol', 'scale', 'val', 'session', 'bg_per_frame_session'])
wr(f'{OUT}/tophat_null_boxes.tsv', nul, ['frame', 'session', 'hs', 'th_rank', 'op_rank', 'op_best', 'pol', 'scale', 'val'])

def line(g, L):
    if not L: return None
    n = len(L); a = np.array([x['th_rank'] for x in L]); b = np.array([x['op_rank'] for x in L])
    f = lambda z, k: f"{100*np.mean(z <= k):.0f}%"
    return (f"| {g} | {n} | {f(a,1)} | {f(a,3)} | {f(a,10)} | {f(a,30)} | {np.median(a):.0f} || "
            f"{f(b,1)} | {f(b,3)} | {f(b,10)} | {f(b,30)} | {np.median(b):.0f} |")
HDR = ['| group | n | TH r=1 | TH <=3 | TH <=10 | TH <=30 | TH med || OP r=1 | OP <=3 | OP <=10 | OP <=30 | OP med |',
       '|---|---|---|---|---|---|---||---|---|---|---|---|']
def tab(title, groups):
    s = [f'\n### {title}\n'] + HDR + [l for l in (line(g, L) for g, L in groups) if l]
    return '\n'.join(s) + '\n'
md = ['## Part 1: top-hat rank of small boxes (hs < 8 px)\n',
      'TH = top-hat rank: 1 + number of background dots (same scale and polarity, >2 px from every box) with a larger value than the '
      'best dot inside the box (+2 px); best over scales 0.3hs<=s<=hs and both polarities. OP = operator rank: 1 + number of '
      'operator objects on no box with a higher score than the best operator object on the box (-inf if none). '
      'found/MISSED = operator at its threshold, organiser matcher.\n']
fm = lambda f: 'found' if f else 'MISSED'
md.append(tab('by session x operator found/missed', [(f'{s} {fm(f)}', [r for r in rows if r['session'] == s and r['found'] == f]) for s in SES for f in (1, 0)]
              + [(f'ALL {fm(f)}', [r for r in rows if r['found'] == f]) for f in (1, 0)]))
cl_all = sorted(set(r['cls'] for r in rows))
md.append(tab('by class x found/missed (all sessions)', [(f'{c} {fm(f)}', [r for r in rows if r['cls'] == c and r['found'] == f]) for c in cl_all for f in (1, 0)]))
md.append(tab('by session x AP class x found/missed', [(f'{s} {c} {fm(f)}', [r for r in rows if r['session'] == s and r['cls'] == c and r['found'] == f])
                                                       for s in SES for c in ('ap_plastic', 'ap_metal') for f in (1, 0)]))
md.append(tab('NULL: random background boxes of similar sizes (300)', [(s, [r for r in nul if r['session'] == s]) for s in SES] + [('ALL', nul)]))
# polarity / scale usage
md.append('\n### polarity and scale of the best rank, missed small boxes\n')
mis = [r for r in rows if not r['found']]
for p in 'WB':
    md.append(f"- {p}: " + ', '.join(f"s={s}: {sum(1 for r in mis if r['pol']==p and r['scale']==s)}" for s in SC))
md.append('\n### false-alarm cost of a threshold at the median missed small mine\n')
md.append('| session | n missed small | median TH rank | => bg dots in own frame above it (median rank-1) | median over missed of mean bg dots/frame above its value (session frames, its pol/scale) | same for operator: median OP rank-1 |')
md.append('|---|---|---|---|---|---|')
for s in SES + ['ALL']:
    L = [r for r in mis if s == 'ALL' or r['session'] == s]
    if not L: continue
    a = np.array([r['th_rank'] for r in L]); c = np.array([r['bg_per_frame_session'] for r in L]); b = np.array([r['op_rank'] for r in L])
    md.append(f'| {s} | {len(L)} | {np.median(a):.0f} | {np.median(a)-1:.0f} | {np.median(c):.0f} | {np.median(b)-1:.0f} |')
md.append('\nBackground dots per frame (all, before any threshold), mean over frames: ' + ', '.join(
    f"{k}: {np.mean([len(FR[f]['bg'][k]) for f in IDS]):.0f}" for k in ['W1', 'W2', 'W3', 'W4', 'W6', 'B1', 'B2', 'B3', 'B4', 'B6']))
md.append(f"\nCheck: small missed boxes found by this script: {len(mis)} (AP {sum(r['cls'].startswith('ap') for r in mis)}, AT {sum(r['cls'].startswith('at') for r in mis)}); small boxes total {len(rows)}.")
open(f'{OUT}/tophat_tables.md', 'w').write('\n'.join(md) + '\n'); print('\n'.join(md))
