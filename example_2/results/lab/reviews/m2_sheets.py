"""Error sheets for round-2 operator: errors.tsv + contact sheets in /tmp/revM2/sheets/."""
import sys, csv, pickle, numpy as np
from PIL import Image, ImageDraw, ImageFont
LAB = '/lab'
sys.path.insert(0, LAB + '/work/lib')
from evalmines import count
OUT = '/tmp/revM2/sheets'
H, W = 512, 640
CW = 150  # crop width after upscale

def session(f):
    n = int(f[1:])
    return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
SORD = {'morning': 0, 'noon': 1, 'afternoon': 2}
STAT = {0: 'visible', 1: 'thermal'}

preds, infos = pickle.load(open('/tmp/revM2/base_full.pkl', 'rb'))
acc = {}
with open(LAB + '/work/r2/tables/account_final_r2_answers.tsv') as fh:
    for r in csv.DictReader(fh, delimiter='\t'):
        acc[(r['frame'], round(float(r['y'])), round(float(r['x'])))] = (r['category'], r['site_label'])

fids = sorted(preds)
misses, fas = [], []
tot = dict(ap=0, at=0, fa=0)
data = {}
anom = []
for f in fids:
    o = np.load(f'{LAB}/organiser_runs/round_2/outputs/{f}.npz')
    mines = o['mines']; thr = float(o['threshold'])
    t = np.load(f'{LAB}/data/{f}/frame_target.npz')
    boxes = t['boxes'].reshape(-1, 4).astype(float); classes = [str(c) for c in t['classes']]
    c = count(mines, thr, boxes, classes)
    tot['ap'] += c['ap_miss']; tot['at'] += c['at_miss']; tot['fa'] += c['fa']
    P = preds[f]; I = infos[f]; T = I['T']; U = I['U']; fo = np.asarray(I['founder']).astype(int); ob = I['ob']
    # same set of rows (order differs; lookups below are by coordinates)
    if len(P) != len(mines) or set(map(tuple, np.round(P, 6))) != set(map(tuple, np.round(mines, 6))):
        pa = set(map(tuple, P[:, :2])); oa = set(map(tuple, mines[:, :2]))
        A = set(map(tuple, P[P[:, 2] >= 0, :2])); B = set(map(tuple, mines[mines[:, 2] >= thr, :2]))
        anom.append(f'{f}: base_full.pkl has {len(P)} objects vs {len(mines)} organiser rows '
                    f'({len(pa - oa)} positions only in pkl, {len(oa - pa)} only in organiser, all with negative score; '
                    f'scores differ by up to ~1e-6 elsewhere); answers (score>=0) identical: {A == B}')
    kept = c['kept']
    data[f] = (boxes, classes, kept)
    def obj(i):
        k = fo[i]
        return dict(y=P[i, 0], x=P[i, 1], r=T[k, 2], vV=U[k, 0], vTh=U[k, 1], Ls=ob[i, 2], L=P[i, 2],
                    stat=STAT.get(int(T[k, 3]), str(T[k, 3])))
    for j in np.where(~c['taken'])[0]:
        y0, x0, y1, x1 = boxes[j]
        h = ((y1 - y0) / 2 + (x1 - x0) / 2) / 2
        border = y0 <= 2 or x0 <= 2 or y1 >= H - 1 - 2 or x1 >= W - 1 - 2
        inb = lambda yy, xx: (yy >= y0 - 2) & (yy <= y1 + 2) & (xx >= x0 - 2) & (xx <= x1 + 2)
        io = np.where(inb(P[:, 0], P[:, 1]))[0]
        best = obj(io[np.argmax(P[io, 2])]) if len(io) else None
        ic = inb(T[:, 0], T[:, 1])
        mvV = U[ic, 0].max() if ic.any() else np.nan
        mvT = U[ic, 1].max() if ic.any() else np.nan
        misses.append(dict(frame=f, session=session(f), cls=classes[j], box=boxes[j], j=j, h=h, border=border,
                           obj=best, maxvV=mvV, maxvTh=mvT, cy=(y0 + y1) / 2, cx=(x0 + x1) / 2))
    for a in np.where(c['assign'] < 0)[0]:
        y, x, s = kept[a]
        ii = np.where((P[:, 0] == y) & (P[:, 1] == x) & np.isclose(P[:, 2], s))[0]
        if len(ii) != 1:
            ii = np.where((P[:, 0] == y) & (P[:, 1] == x))[0]
            anom.append(f'{f}: FA at ({y},{x}) matched {len(ii)} objects by score')
        ob_ = obj(ii[0])
        cat, lab = acc.get((f, round(y), round(x)), ('NA', ''))
        if cat == 'NA':
            anom.append(f'{f}: FA ({y},{x}) not in account table')
        fas.append(dict(frame=f, session=session(f), obj=ob_, cat=cat, lab=lab, y=y, x=x,
                        dborder=min(y, x, H - 1 - y, W - 1 - x)))

print('totals', tot)
if (tot['ap'], tot['at'], tot['fa']) != (91, 62, 138):
    anom.append(f'TOTALS MISMATCH: {tot} (expected 91/62/138)')

misses.sort(key=lambda m: (SORD[m['session']], m['cls'], m['frame']))
fas.sort(key=lambda m: (m['cat'], SORD[m['session']], m['frame']))
for k, m in enumerate(misses): m['id'] = f'M{k+1:03d}'
for k, m in enumerate(fas): m['id'] = f'F{k+1:03d}'

g = lambda v: '' if v is None or (isinstance(v, float) and np.isnan(v)) else f'{v:.3f}'
with open(OUT + '/errors.tsv', 'w') as fh:
    fh.write('\t'.join(['id', 'kind', 'frame', 'session', 'class', 'box_y0', 'box_x0', 'box_y1', 'box_x1', 'half_size',
                        'touches_border', 'y', 'x', 'r', 'v_V', 'v_Th', 'L_sensor', 'L_final', 'founder_stat',
                        'max_vV_cand_in_box', 'max_vTh_cand_in_box', 'category', 'site_label', 'dist_border']) + '\n')
    for m in misses:
        o = m['obj'] or {}
        b = [str(int(v)) for v in m['box']]
        row = [m['id'], 'miss', m['frame'], m['session'], m['cls']] + b + [f"{m['h']:.2f}", str(int(m['border']))]
        row += [g(o.get(k)) for k in ('y', 'x', 'r', 'vV', 'vTh', 'Ls', 'L')] + [o.get('stat', 'no_object')]
        row += [g(m['maxvV']), g(m['maxvTh']), '', '', '']
        fh.write('\t'.join(row) + '\n')
    for m in fas:
        o = m['obj']
        row = [m['id'], 'false_answer', m['frame'], m['session'], '', '', '', '', '', '', '']
        row += [g(o[k]) for k in ('y', 'x', 'r', 'vV', 'vTh', 'Ls', 'L')] + [o['stat'], '', '', m['cat'], m['lab'], g(m['dborder'])]
        fh.write('\t'.join(row) + '\n')

font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
imgs = {}
def img(f):
    if f not in imgs:
        imgs.clear()
        imgs[f] = (np.load(f'{LAB}/data/{f}/rgb.npy'), np.load(f'{LAB}/data/{f}/lwir.npy'))
    return imgs[f]

def crop(f, cy, cx, hw, mark_box=None, fa=None):
    """returns PIL image of RGB|LWIR crops; coordinates in pixels (rows=y, cols=x)."""
    boxes, classes, kept = data[f]
    ya, yb = int(max(0, round(cy - hw))), int(min(H, round(cy + hw) + 1))
    xa, xb = int(max(0, round(cx - hw))), int(min(W, round(cx + hw) + 1))
    s = CW / (xb - xa)
    ch = max(1, int(round((yb - ya) * s)))
    out = []
    for arr in img(f):
        im = Image.fromarray(arr[ya:yb, xa:xb]).resize((CW, ch), Image.NEAREST)
        d = ImageDraw.Draw(im)
        P = lambda y, x: ((x - xa + 0.5) * s, (y - ya + 0.5) * s)  # pixel centre
        for j, (y0, x0, y1, x1) in enumerate(boxes):
            if y1 < ya or y0 >= yb or x1 < xa or x0 >= xb: continue
            # rectangle drawn just outside the box pixels
            p0 = ((x0 - xa) * s - 1, (y0 - ya) * s - 1); p1 = ((x1 + 1 - xa) * s, (y1 + 1 - ya) * s)
            d.rectangle([p0, p1], outline=(255, 0, 0) if j == mark_box else (255, 255, 0), width=1)
        for (y, x, sc) in kept:
            if not (ya <= y < yb and xa <= x < xb): continue
            if fa is not None and y == fa[0] and x == fa[1]: continue
            px, py = P(y, x); a = 4
            d.line([(px - a, py), (px + a, py)], fill=(0, 255, 0)); d.line([(px, py - a), (px, py + a)], fill=(0, 255, 0))
        if fa is not None:
            px, py = P(fa[0], fa[1]); rr = max(fa[2] * s, 3)
            d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=(255, 0, 0), width=1)
        out.append(im)
    return out

def sheet(items, prefix, render):
    TW, GAP, TXT = 2 * CW + 6, 8, 32
    for si in range(0, len(items), 30):
        chunk = items[si:si + 30]
        tiles = [render(m) for m in chunk]
        rowh = []
        for r in range(5):
            hs = [max(t[0][0].height, t[0][1].height) for t in tiles[r * 6:(r + 1) * 6]]
            if hs: rowh.append(max(hs) + TXT + GAP)
        S = Image.new('RGB', (6 * (TW + GAP) + GAP, sum(rowh) + GAP), (40, 40, 40))
        d = ImageDraw.Draw(S)
        yy = GAP
        for r in range(len(rowh)):
            for c_ in range(6):
                k = r * 6 + c_
                if k >= len(tiles): break
                (a, b), (l1, l2) = tiles[k]
                x0 = GAP + c_ * (TW + GAP)
                S.paste(a, (x0, yy)); S.paste(b, (x0 + CW + 6, yy))
                th = max(a.height, b.height)
                d.text((x0, yy + th + 2), l1, fill=(255, 255, 255), font=font)
                d.text((x0, yy + th + 16), l2, fill=(255, 255, 255), font=font)
            yy += rowh[r]
        S.save(f'{OUT}/{prefix}_{si // 30 + 1:02d}.png')
    return (len(items) + 29) // 30

def rmiss(m):
    hw = max(24, 3 * m['h'])
    im = crop(m['frame'], m['cy'], m['cx'], hw, mark_box=m['j'])
    o = m['obj']
    l2 = 'no object' if o is None else f"vV={o['vV']:.1f} vTh={o['vTh']:.1f} Ls={o['Ls']:.1f} L={o['L']:.1f}"
    return im, (f"{m['id']} {m['frame']} {m['cls']} h={m['h']:.1f}", l2)

def rfa(m):
    o = m['obj']; hw = max(24, 4 * o['r'])
    im = crop(m['frame'], m['y'], m['x'], hw, fa=(m['y'], m['x'], o['r']))
    return im, (f"{m['id']} {m['frame']} {m['cat']} r={o['r']:.1f}",
                f"vV={o['vV']:.1f} vTh={o['vTh']:.1f} Ls={o['Ls']:.1f} L={o['L']:.1f}")

nm = sheet(misses, 'miss', rmiss)
nf = sheet(fas, 'fa', rfa)
from collections import Counter
with open(OUT + '/README.txt', 'w') as fh:
    fh.write(f"Round-2 operator errors (217 frames).\nTotals: AP missed {tot['ap']}, AT missed {tot['at']}, false answers {tot['fa']}.\n")
    fh.write(f"Sheets: {nm} miss sheets (miss_XX.png), {nf} false-answer sheets (fa_XX.png), 30 tiles each (6x5).\n")
    fh.write('Misses by session/class: ' + str(dict(Counter((m['session'], m['cls']) for m in misses))) + '\n')
    fh.write('Misses with no object inside box(+2px): ' + str(sum(m['obj'] is None for m in misses)) + '\n')
    fh.write('Misses touching border: ' + str(sum(m['border'] for m in misses)) + '\n')
    fh.write('FA by category: ' + str(dict(Counter(m['cat'] for m in fas))) + '\n')
    fh.write('FA by session: ' + str(dict(Counter(m['session'] for m in fas))) + '\n')
    fh.write('Tile: left RGB, right LWIR, same window; yellow = target boxes (red = the missed box), green cross = operator answer (score>=0), '
             'red circle (radius r) = the false answer. Miss window half-width max(24,3h), FA max(24,4r), clipped at frame; nearest upscale to 150 px wide.\n')
    fh.write('Anomalies: ' + ('; '.join(anom) if anom else 'none found (totals match 91/62/138; preds rows identical to organiser rows; all FA found in account table).') + '\n')
print(nm, nf, anom[:10])
