# S2_F part 2: core/rim thermal statistic of AT mines vs a disc statistic, against per-frame nulls.
# read-only on the lab; outputs /tmp/S2/F/ring_boxes.tsv, ring_tables.md, metal_ring.png
import os, sys, numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from PIL import Image, ImageDraw, ImageFont
ROOT = '/lab'
sys.path.insert(0, ROOT + '/reviews'); sys.path.insert(0, ROOT + '/work/r2/layout')
from S1_C_common import match
import layout_tools as lt
OUT = '/tmp/S2/F'; os.makedirs(OUT, exist_ok=True)
H, W = 512, 640; SH = 6; NNULL = 2000
rng = np.random.default_rng(12345)
IDS = ['f%04d' % i for i in range(1, 218)]
def session(fid):
    i = int(fid[1:]); return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')

YY, XX = np.mgrid[-60:61, -60:61]; RR = np.hypot(YY, XX)
def ker(a, b):  # annulus a<=rho<=b (a=0 -> disc)
    k = ((RR <= b) & (RR >= a)).astype(float)
    if k.sum() == 0: k[60, 60] = 1
    nz = np.nonzero(k.any(0))[0]; lo, hi = nz.min(), nz.max()
    return k[lo:hi + 1, lo:hi + 1]

def maps(tau, valid, r):
    def m(a, b):
        k = ker(a * r, b * r)
        num = fftconvolve(tau * valid, k, mode='same'); den = fftconvolve(valid, k, mode='same')
        return num / np.maximum(den, 1e-6)
    d035 = m(0, 0.35); a1 = m(0.6, 1.1); a2 = m(1.5, 2.2); dr = m(0, 1.0); a3 = m(1.3, 2.0)
    C = a1 - d035; R = a1 - 0.5 * (d035 + a2); K = np.abs(dr - a3)
    fp = np.ones((2 * SH + 1, 2 * SH + 1), bool)
    return [ndi.maximum_filter(X, footprint=fp, mode='constant', cval=-np.inf) for X in (C, R, K)]

rows = []
for fid in IDS:
    t = np.load(f'{ROOT}/data/{fid}/frame_target.npz')
    boxes = t['boxes'].astype(float); cls = np.array(t['classes']).astype(str)
    if len(boxes) == 0: continue
    o = np.load(f'{ROOT}/organiser_runs/round_2/outputs/{fid}.npz')
    m = o['mines'].reshape(-1, 3).astype(float); thr = float(o['threshold'])
    ans = m[m[:, 2] >= thr]; _, pt = match(ans[:, :2], ans[:, 2], boxes)
    bs = lt.box_sites(fid)
    sel = np.where(np.char.startswith(cls, 'at'))[0]
    if len(sel) == 0: continue
    lw = np.load(f'{ROOT}/data/{fid}/lwir.npy').astype(float)
    Rc, Gc, Bc = lw[..., 0], lw[..., 1], lw[..., 2]
    tau = Rc + Gc + Bc * np.clip((Gc - 160) / 60, 0, 1); valid = np.ones((H, W))
    bm = np.zeros((H, W), bool)
    for b in boxes.astype(int): bm[b[0]:b[2] + 1, b[1]:b[3] + 1] = True
    dist = ndi.distance_transform_edt(~bm)
    cache = {}
    for j in sel:
        y0, x0, y1, x1 = boxes[j]; hs = np.sqrt((y1 - y0 + 1) * (x1 - x0 + 1)) / 2
        rk = round(hs * 2) / 2
        if rk not in cache:
            Mc, Mr, Mk = maps(tau, valid, rk)
            ok = np.argwhere(dist > 1.1 * rk + SH)
            idx = rng.choice(len(ok), size=min(NNULL, len(ok)), replace=False)
            py, px = ok[idx, 0], ok[idx, 1]
            cache[rk] = (Mc, Mr, Mk, Mc[py, px], Mr[py, px], Mk[py, px])
        Mc, Mr, Mk, nC, nR, nK = cache[rk]
        cy, cx = int(round((y0 + y1) / 2)), int(round((x0 + x1) / 2))
        e = dict(frame=fid, session=session(fid), cls=cls[j], hs=hs, r=rk,
                 site=lt.site_label(int(bs[j])) if bs[j] >= 0 else 'NO_SITE',
                 found=int(pt[j] >= 0), nnull=len(nC), cy=cy, cx=cx)
        for nm, M, nl in (('C', Mc, nC), ('R', Mr, nR), ('K', Mk, nK)):
            v = M[cy, cx]; e[nm] = v
            e[nm + '_pct'] = 100 * np.mean(nl < v)
            e[nm + '_gt95'] = int(v > np.percentile(nl, 95)); e[nm + '_gt99'] = int(v > np.percentile(nl, 99))
        rows.append(e)
    print(fid, len(rows), flush=True)

cols = ['frame', 'session', 'site', 'cls', 'hs', 'r', 'found', 'nnull', 'C', 'C_pct', 'C_gt95', 'C_gt99',
        'R', 'R_pct', 'R_gt95', 'R_gt99', 'K', 'K_pct', 'K_gt95', 'K_gt99', 'cy', 'cx']
with open(f'{OUT}/ring_boxes.tsv', 'w') as f:
    f.write('\t'.join(cols) + '\n')
    for e in rows:
        f.write('\t'.join(f'{e[c]:.3f}' if isinstance(e[c], float) else str(e[c]) for c in cols) + '\n')

def tab(title, groups):
    s = [f'\n### {title}\n', '| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for g, lst in groups:
        if not lst: continue
        n = len(lst); f = lambda k: f"{100*np.mean([x[k] for x in lst]):.0f}%"
        s.append(f"| {g} | {n} | {f('C_gt95')} | {f('C_gt99')} | {f('R_gt95')} | {f('R_gt99')} | {f('K_gt95')} | {f('K_gt99')} | "
                 f"{np.median([x['C_pct'] for x in lst]):.0f} | {np.median([x['K_pct'] for x in lst]):.0f} |")
    return '\n'.join(s) + '\n'

def hb(h): return '<9' if h < 9 else ('9-13' if h < 13 else '>=13')
md = ['## Part 2: core/rim thermal statistic (AT boxes)\n',
      'Per box: max over +-6 px centre shifts; compared with the same max at up to 2000 random centres per frame and r '
      '(centres farther than 1.1r+6 px from every box). gt95/gt99 = share of boxes above the frame null 95th/99th percentile. '
      'Chance level: 5% / 1%.\n']
from collections import Counter
sc = Counter(e['site'] for e in rows)
sites = sorted([s for s, c in sc.items() if c >= 15 and s != 'NO_SITE'], key=lambda s: (s.split(':')[0], int(s.split(':')[1]) if s.split(':')[1].isdigit() else 0))
md.append(tab('per site (>=15 boxes)', [(f"{s} ({Counter(e['cls'] for e in rows if e['site']==s).most_common(1)[0][0]})",
                                         [e for e in rows if e['site'] == s]) for s in sites]))
SES = ['morning', 'noon', 'afternoon']
md.append(tab('per session x class', [(f'{s} {c}', [e for e in rows if e['session'] == s and e['cls'] == c]) for s in SES for c in ('at_metal', 'at_plastic')]))
md.append(tab('per session x class x operator found/missed', [(f"{s} {c} {'found' if fo else 'MISSED'}", [e for e in rows if e['session'] == s and e['cls'] == c and e['found'] == fo])
                                                              for s in SES for c in ('at_metal', 'at_plastic') for fo in (1, 0)]))
md.append(tab('per session x class x half-size', [(f'{s} {c} hs {b}', [e for e in rows if e['session'] == s and e['cls'] == c and hb(e['hs']) == b])
                                                  for s in SES for c in ('at_metal', 'at_plastic') for b in ('<9', '9-13', '>=13')]))
for st in ('morning:10', 'morning:11'):
    L = [e for e in rows if e['site'] == st]
    md.append(tab(f'{st} by found/missed and half-size', [(f"{'found' if fo else 'MISSED'} hs {b}", [e for e in L if e['found'] == fo and hb(e['hs']) == b])
                                                         for fo in (1, 0) for b in ('<9', '9-13', '>=13')] +
                  [(f"{'found' if fo else 'MISSED'} all", [e for e in L if e['found'] == fo]) for fo in (1, 0)]))
open(f'{OUT}/ring_tables.md', 'w').write('\n'.join(md))
print('\n'.join(md))

# ---- montage of morning:10
L = sorted([e for e in rows if e['site'] == 'morning:10'], key=lambda e: e['frame'])
pick = []
for fo in (0, 1):
    G = [e for e in L if e['found'] == fo]
    idx = np.unique(np.round(np.linspace(0, len(G) - 1, min(12, len(G)))).astype(int))
    pick += [G[i] for i in idx]
T = 180; CAP = 28; font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
ncol = 6; nrow = int(np.ceil(len(pick) / ncol))
sheet = Image.new('RGB', (ncol * (T + 4), nrow * (T + CAP + 4) + 20), (30, 30, 30))
ImageDraw.Draw(sheet).text((4, 3), 'morning:10 (at_metal) lwir, window +-2r, x6 bicubic (shown at 180 px). Rows 1-2 MISSED, rows 3-4 found. Circles: r and 0.35r at box centre.', fill=(255, 255, 255), font=font)
for k, e in enumerate(pick):
    lw = np.load(f'{ROOT}/data/{e["frame"]}/lwir.npy')
    hw = int(np.ceil(2 * e['hs'])); cy, cx = e['cy'], e['cx']
    cr = np.zeros((2 * hw + 1, 2 * hw + 1, 3), np.uint8)
    ys, xs, ye, xe = max(0, cy - hw), max(0, cx - hw), min(H, cy + hw + 1), min(W, cx + hw + 1)
    cr[ys - (cy - hw):ye - (cy - hw), xs - (cx - hw):xe - (cx - hw)] = lw[ys:ye, xs:xe]
    im = Image.fromarray(cr).resize((cr.shape[1] * 6, cr.shape[0] * 6), Image.BICUBIC).resize((T, T), Image.BICUBIC)
    dr = ImageDraw.Draw(im); s = T / (2 * hw + 1); c0 = (hw + 0.5) * s
    for rr in (e['hs'], 0.35 * e['hs']):
        dr.ellipse([c0 - rr * s, c0 - rr * s, c0 + rr * s, c0 + rr * s], outline=(0, 255, 0))
    tile = Image.new('RGB', (T, T + CAP), (30, 30, 30)); tile.paste(im, (0, CAP))
    d2 = ImageDraw.Draw(tile)
    d2.text((2, 1), f"{e['frame']} {'MISS' if not e['found'] else 'found'} hs={e['hs']:.1f}", fill=(255, 120, 120) if not e['found'] else (255, 255, 255), font=font)
    d2.text((2, 14), f"pct C={e['C_pct']:.1f} K={e['K_pct']:.1f} R={e['R_pct']:.1f}", fill=(255, 255, 255), font=font)
    sheet.paste(tile, ((k % ncol) * (T + 4), 20 + (k // ncol) * (T + CAP + 4)))
sheet.save(f'{OUT}/metal_ring.png'); print('montage', len(pick))
