"""Round-3 error sheets (Reviewer M3): /tmp/revM3/errors.tsv + /tmp/revM3/sheets/*.png + INDEX.md.
Needs /tmp/revM3/info.pkl from reviews/m3_sheets_run.py. Run from the lab root."""
import os, sys, csv, pickle, numpy as np
from PIL import Image, ImageDraw, ImageFont
LAB = '/lab'
os.chdir(LAB)
sys.path.insert(0, LAB + '/work/lib')
from evalmines import count
sys.path.insert(0, 'work/r3')
import labels
LT = labels.layout('r3')
OUT = '/tmp/revM3'; SH = OUT + '/sheets'
os.makedirs(SH, exist_ok=True)
H, W = 512, 640
HALF, Z = 48, 3          # 96x96 crop, x3

def session(f):
    n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
SORD = {'morning': 0, 'noon': 1, 'afternoon': 2}
STAT = {0: 'V', 1: 'Th'}

D = pickle.load(open(OUT + '/info.pkl', 'rb'))
fids = sorted(D)
tot = dict(ap=0, at=0, fa=0); anom = []; data = {}; misses = []; fas = []

def site_name(sid):
    return LT.site_label(int(sid)) if sid >= 0 else ''

def rect_dist(y, x, b):
    dy = max(b[0] - y, 0, y - b[2]); dx = max(b[1] - x, 0, x - b[3]); return float(np.hypot(dy, dx))

for f in fids:
    o = np.load(f'organiser_runs/round_3/outputs/{f}.npz'); mines = o['mines'].reshape(-1, 3); thr = float(o['threshold'])
    t = np.load(f'data/{f}/frame_target.npz'); B = t['boxes'].reshape(-1, 4).astype(float); cls = [str(c) for c in t['classes']]
    c = count(mines, thr, B, cls); tot['ap'] += c['ap_miss']; tot['at'] += c['at_miss']; tot['fa'] += c['fa']
    out, I = D[f]; T = I['T']; U = I['U']; dec = np.asarray(I['decider']).astype(int); order = np.asarray(I['order']).astype(int)
    owner = np.asarray(I['owner']).astype(int)
    if len(out) != len(mines) or np.abs(out - mines).max() > 1e-6:
        anom.append(f'{f}: rerun differs from organiser output (n {len(out)} vs {len(mines)})')
    kept = c['kept']; ass = c['assign']
    data[f] = (B, kept, ass)
    nans = len(kept)
    fr = dict(d0=I['d0'], P1=I['p_pattern'], nans=nans, a=np.asarray(I['par_a']).ravel(), q=float(np.median(I['par_q'])))
    registered = LT.registered(f); bsites = LT.box_sites(f) if registered else -np.ones(len(B), int)
    def obj(i):
        k = dec[i]
        return dict(y=out[i, 0], x=out[i, 1], r=float(I['r'][i]), band=int(T[k, 4]), stat=STAT.get(int(T[k, 3]), str(T[k, 3])),
                    Ls=float(I['L_sensor'][i]), L=float(out[i, 2]), uV=float(U[k, 0]), uTh=float(U[k, 1]),
                    n=int((owner == order[i]).sum()))
    for j in np.where(~c['taken'])[0]:
        y0, x0, y1, x1 = B[j]; hs = ((y1 - y0) + (x1 - x0)) / 4
        border = y0 <= 0 or x0 <= 0 or y1 >= H - 1 or x1 >= W - 1
        inb = lambda yy, xx: (yy >= y0 - 2) & (yy <= y1 + 2) & (xx >= x0 - 2) & (xx <= x1 + 2)
        io = np.where(inb(out[:, 0], out[:, 1]))[0]
        best = obj(io[0]) if len(io) else None           # out is sorted best first
        ic = inb(T[:, 0], T[:, 1])
        misses.append(dict(kind='miss', frame=f, session=session(f), cls=cls[j], box=B[j], j=j, hs=hs, border=border,
                           site=site_name(bsites[j]), obj=best, nobj_box=len(io),
                           maxV=float(U[ic, 0].max()) if ic.any() else np.nan, maxTh=float(U[ic, 1].max()) if ic.any() else np.nan,
                           ncand=int(ic.sum()), cy=(y0 + y1) / 2, cx=(x0 + x1) / 2, fr=fr))
    for a in np.where(ass < 0)[0]:
        y, x, s = kept[a]
        ii = np.where((np.abs(out[:, 0] - y) < 1e-6) & (np.abs(out[:, 1] - x) < 1e-6) & (np.abs(out[:, 2] - s) < 1e-5))[0]
        if len(ii) != 1: anom.append(f'{f}: FA ({y},{x}) matched {len(ii)} rerun rows')
        lab, bi, site = labels.point_labels(f, np.array([y]), np.array([x]), B, 'r3')
        db = min(rect_dist(y, x, b) for b in B) if len(B) else np.nan
        fas.append(dict(kind='fa', frame=f, session=session(f), y=y, x=x, obj=obj(ii[0]) if len(ii) else None,
                        code=int(lab[0]), site=site_name(site[0]), dbox=db, dborder=min(y, x, H - 1 - y, W - 1 - x), fr=fr))

print('totals', tot)
if (tot['ap'], tot['at'], tot['fa']) != (90, 61, 142): anom.append(f'TOTALS MISMATCH {tot}')

# cross-check site names against the lab's account of answers
acc = {}
with open('work/r3/tables/account_final_r3_answers.tsv') as fh:
    for r in csv.DictReader(fh, delimiter='\t'):
        acc[(r['frame'], round(float(r['y'])), round(float(r['x'])))] = r['site_label']
for m in fas:
    k = (m['frame'], round(m['y']), round(m['x']))
    if k not in acc: anom.append(f"{m['frame']} FA ({m['y']},{m['x']}) not in account_final_r3_answers.tsv")
    elif acc[k] != m['site']: m['site_acc'] = acc[k]
nsite_diff = sum('site_acc' in m for m in fas)
if nsite_diff: anom.append(f'{nsite_diff} FA whose point_labels site differs from account site_label (account label kept in column site_account)')

for k, m in enumerate(misses): m['id'] = f'M{k + 1:03d}'
for k, m in enumerate(fas): m['id'] = f'F{k + 1:03d}'

g = lambda v, p=3: '' if v is None or (isinstance(v, float) and np.isnan(v)) else f'{v:.{p}f}'
cols = ['id', 'kind', 'frame', 'session', 'class', 'box_y0', 'box_x0', 'box_y1', 'box_x1', 'half_size', 'touches_border',
        'site', 'site_account', 'label_code', 'obj_y', 'obj_x', 'obj_r', 'obj_band', 'founder_stat', 'L_sensor', 'L_final',
        'U_visible', 'U_thermal', 'n_cand_obj', 'n_obj_in_box', 'max_Uvis_cand_in_box', 'max_Uth_cand_in_box', 'n_cand_in_box',
        'dist_box_edge', 'dist_border', 'd0', 'p_pattern', 'n_answers_frame', 'par_a1', 'par_a2', 'par_q_median']
with open(OUT + '/errors.tsv', 'w') as fh:
    fh.write('\t'.join(cols) + '\n')
    for m in misses + fas:
        o = m['obj'] or {}; fr = m['fr']; ms = m['kind'] == 'miss'
        row = [m['id'], m['kind'], m['frame'], m['session'], m['cls'] if ms else '']
        row += [str(int(v)) for v in m['box']] if ms else [''] * 4
        row += [g(m['hs'], 2), 'yes' if m['border'] else 'no'] if ms else ['', '']
        row += [m['site'], m.get('site_acc', ''), '' if ms else str(m['code'])]
        if o:
            row += [g(o['y'], 1), g(o['x'], 1), g(o['r'], 2), str(o['band']), o['stat'], g(o['Ls']), g(o['L']), g(o['uV']), g(o['uTh']), str(o['n'])]
        else:
            row += ['no_object'] + [''] * 9
        row += [str(m['nobj_box']), g(m['maxV']), g(m['maxTh']), str(m['ncand'])] if ms else [''] * 4
        row += ['', ''] if ms else [g(m['dbox'], 2), g(m['dborder'], 1)]
        row += [g(fr['d0'], 2), g(fr['P1']), str(fr['nans'])] + [g(float(v), 4) for v in fr['a'][:2]] + [g(fr['q'], 4)]
        fh.write('\t'.join(row) + '\n')

# ---------------------------------------------------------------- sheets
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 15)
_img = {}
def img(f):
    if f not in _img:
        _img.clear()
        _img[f] = [np.pad(np.load(f'data/{f}/{n}.npy'), ((HALF + 2, HALF + 2), (HALF + 2, HALF + 2), (0, 0)), mode='reflect') for n in ('rgb', 'lwir')]
    return _img[f]

def crop(f, cy, cx, circ=None):
    B, kept, ass = data[f]
    ya = int(round(cy)) - HALF; xa = int(round(cx)) - HALF; S = 2 * HALF * Z
    P = lambda y, x: ((x - xa + 0.5) * Z, (y - ya + 0.5) * Z)
    ims = []
    for arr in img(f):
        a = arr[ya + HALF + 2: ya + HALF + 2 + 2 * HALF, xa + HALF + 2: xa + HALF + 2 + 2 * HALF]
        im = Image.fromarray(np.ascontiguousarray(a)).resize((S, S), Image.NEAREST); d = ImageDraw.Draw(im)
        # frame border (pixel edges)
        for e, horiz in ((0 - ya, True), (H - ya, True), (0 - xa, False), (W - xa, False)):
            if 0 < e < 2 * HALF:
                p = e * Z
                d.line([(0, p), (S, p)] if horiz else [(p, 0), (p, S)], fill=(255, 0, 255), width=2)
        for (y0, x0, y1, x1) in B:
            if y1 < ya or y0 >= ya + 2 * HALF or x1 < xa or x0 >= xa + 2 * HALF: continue
            d.rectangle([((x0 - xa) * Z - 1, (y0 - ya) * Z - 1), ((x1 + 1 - xa) * Z, (y1 + 1 - ya) * Z)], outline=(255, 255, 255), width=1)
        if circ is not None:
            px, py = P(circ[0], circ[1]); rr = max(circ[2] * Z, 3)
            d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=(0, 255, 255), width=2)
        for (y, x, s), aa in zip(kept, ass):
            if not (ya <= y < ya + 2 * HALF and xa <= x < xa + 2 * HALF): continue
            px, py = P(y, x); k = 6; col = (255, 40, 40) if aa >= 0 else (255, 255, 0)
            d.line([(px - k, py), (px + k, py)], fill=col, width=2); d.line([(px, py - k), (px, py + k)], fill=col, width=2)
        ims.append(im)
    return ims

def line2(o, fr):
    P1 = 'NA' if fr['P1'] is None else f"{fr['P1']:.2f}"
    if o is None: return f'no object  P1 {P1}'
    return f"Ls {o['Ls']:.1f} L {o['L']:.1f} V {o['uV']:.1f} Th {o['uTh']:.1f} r {o['r']:.1f} n {o['n']} P1 {P1}"

def rmiss(m):
    o = m['obj']
    ims = crop(m['frame'], m['cy'], m['cx'], None if o is None else (o['y'], o['x'], o['r']))
    cl = m['cls'].upper().split('_'); cl = cl[0] + '_' + cl[1].lower()
    l1 = f"{m['id']} {m['frame']} {m['session']} {cl} hs {m['hs']:.1f} site {m['site'] or '-'}"
    l2 = line2(o, m['fr'])
    if o is None: l2 += f"  maxV {m['maxV']:.1f} maxTh {m['maxTh']:.1f}" if m['ncand'] else '  no cand'
    return ims, (l1, l2)

def rfa(m):
    ims = crop(m['frame'], m['y'], m['x'])
    l1 = f"{m['id']} {m['frame']} {m['session']} code {m['code']} site {m['site'] or '-'} dbox {m['dbox']:.0f} dbrd {m['dborder']:.0f}"
    return ims, (l1, line2(m['obj'], m['fr']))

NC, NR, GAP, TXT = 3, 4, 10, 40
def sheets(items, prefix, render):
    S = 2 * HALF * Z; TW = 2 * S + 4; index = []
    for si in range(0, len(items), NC * NR):
        chunk = items[si:si + NC * NR]
        sheet = Image.new('RGB', (NC * (TW + GAP) + GAP, NR * (S + TXT + GAP) + GAP), (30, 30, 30)); d = ImageDraw.Draw(sheet)
        for k, m in enumerate(chunk):
            (a, b), (l1, l2) = render(m); r, c_ = divmod(k, NC)
            x0 = GAP + c_ * (TW + GAP); y0 = GAP + r * (S + TXT + GAP)
            d.text((x0, y0), l1, fill=(255, 255, 255), font=FONT); d.text((x0, y0 + 18), l2, fill=(255, 255, 255), font=FONT)
            sheet.paste(a, (x0, y0 + TXT)); sheet.paste(b, (x0 + S + 4, y0 + TXT))
        name = f'{prefix}_{si // (NC * NR) + 1:02d}.png'; sheet.save(f'{SH}/{name}')
        index.append((name, [m['id'] for m in chunk]))
    return index

def site_key(m):
    s = m['site']
    if s: return (0, int(s.split(':')[1]), '')
    return (1, 0, m['cls'])
ms_sorted = sorted(misses, key=lambda m: (SORD[m['session']], site_key(m), m['frame']))
fa_sorted = sorted(fas, key=lambda m: (m['code'], SORD[m['session']], m['frame']))
for fn in os.listdir(SH):
    if fn.endswith('.png'): os.remove(f'{SH}/{fn}')
im_ = sheets(ms_sorted, 'miss', rmiss); if_ = sheets(fa_sorted, 'false', rfa)
with open(SH + '/INDEX.md', 'w') as fh:
    fh.write(f"# Round-3 organiser run, errors on 217 frames\n\nTotals: AP missed {tot['ap']}, AT missed {tot['at']}, answers on no box {tot['fa']}.\n\n")
    fh.write('Tile: left visible, right thermal; 96x96 source px centred on the box centre / answer, x3 nearest; reflect-padded, '
             'frame border = magenta line. White = target boxes; red cross = answer matched to a box; yellow cross = unmatched answer; '
             'cyan circle (radius r) = best object (by final L) whose founder lies in the missed box (+-2 px). '
             'Line 2: Ls = L_sensor, L = final log-odds, V/Th = founder evidences U, r = radius, n = candidates of the object, P1 = p_pattern of frame. '
             'FA line 1: code = point_labels r3 code (0 no site, 1 unboxed site, 3 beside boxed site, -1 unregistered), dbox = distance to nearest box edge, dbrd = distance to frame border. '
             'Misses ordered by (session, site, frame), sites first then site-less by class; false answers by (code, session, frame). '
             'Layout 3 columns x 4 rows (12 tiles) to keep sheets under 1,800 px wide.\n\n')
    for name, ids in im_ + if_:
        fh.write(f"- {name}: {', '.join(ids)}\n")
    fh.write('\nAnomalies: ' + ('; '.join(anom) if anom else 'none') + '\n')
print(len(im_), len(if_), anom)
