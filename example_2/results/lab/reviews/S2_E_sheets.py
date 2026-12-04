# S2_E: contact sheets of every error of the organiser's round_2 run (read-only on the lab; outputs in /tmp/S2/E)
import sys, os, csv, numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = '/lab'
sys.path.insert(0, ROOT + '/reviews'); sys.path.insert(0, ROOT + '/work/r2/layout')
from S1_C_common import box_dist, match
import layout_tools as lt
OUT = '/tmp/S2/E'; os.makedirs(OUT, exist_ok=True)
IDS = ['f%04d' % i for i in range(1, 218)]; H, W = 512, 640

def session(fid):
    i = int(fid[1:]); return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')

def load(fid):
    t = np.load(f'{ROOT}/data/{fid}/frame_target.npz')
    o = np.load(f'{ROOT}/organiser_runs/round_2/outputs/{fid}.npz')
    return t['boxes'].astype(float), np.array(t['classes']).astype(str), o['mines'].reshape(-1, 3).astype(float), float(o['threshold'])

# ---- 1. reproduce counts
off = {r['frame']: (int(r['ap_missed']), int(r['at_missed']), int(r['false_mines']))
       for r in csv.DictReader(open(f'{ROOT}/organiser_runs/round_2/errors_by_frame.csv'))}
acc = {}
for r in csv.DictReader(open(f'{ROOT}/work/r2/tables/account_final_r2_answers.tsv'), delimiter='\t'):
    acc.setdefault(r['frame'], []).append(r)

F = {}; errs = []; found = []; diff = []; tot = np.zeros(3, int)
for fid in IDS:
    boxes, cls, m, thr = load(fid)
    ans = m[m[:, 2] >= thr]
    tp, pt = match(ans[:, :2], ans[:, 2], boxes)
    ap = np.char.startswith(cls, 'ap')
    c = (int(((pt < 0) & ap).sum()), int(((pt < 0) & ~ap).sum()), int((tp < 0).sum()))
    tot += c
    if c != off[fid]: diff.append((fid, c, off[fid]))
    F[fid] = dict(boxes=boxes, cls=cls, m=m, ans=ans, tp=tp, pt=pt)
    at = lt.frame_at_size(fid); bs = lt.box_sites(fid) if len(boxes) else np.zeros(0, int)
    s = session(fid)
    Dall = box_dist(m[:, :2], boxes)
    for j in range(len(boxes)):
        y0, x0, y1, x1 = boxes[j]; cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
        hs = np.sqrt((y1 - y0 + 1) * (x1 - x0 + 1)) / 2
        near = Dall[:, j] <= 2
        best = float(m[near, 2].max()) if near.any() else -99.0
        e = dict(frame=fid, session=s, y=cy, x=cx, half=hs, cls=cls[j], score=np.nan, box=j,
                 site=lt.site_label(int(bs[j])) if bs[j] >= 0 else 'NO_SITE', category='',
                 at=at, border=min(cy, cx, H - 1 - cy, W - 1 - cx), best=best)
        if pt[j] < 0:
            e['kind'] = 'miss_ap' if ap[j] else 'miss_at'; errs.append(e)
        else:
            e['kind'] = 'found'; e['score'] = float(ans[pt[j], 2]); found.append(e)
    fa = np.where(tp < 0)[0]
    if len(fa):
        cp = lt.classify_points(fid, ans[fa, :2])
    for k, i in enumerate(fa):
        y, x, sc = ans[i]
        rr = [r for r in acc.get(fid, []) if np.hypot(float(r['y']) - y, float(r['x']) - x) <= 1.5]
        if rr:
            r = rr[0]; cat = r['category']
            lab = r['site_label'] if r['site_label'] not in ('', '-', 'NA', 'None') else r['nearest_label']
            src = 'account'
        else:
            sid = int(cp['site'][k]); nid = int(cp['nearest'][k])
            if not lt.registered(fid): cat = 'c_unregistered'
            elif sid < 0: cat = 'b_no_site'
            elif cp['boxed'][k]: cat = 'a0_boxed_site'
            else: cat = 'a_unboxed_ge5' if lt.site_info(sid)['n_boxed'] >= 5 else 'a_unboxed_lt5'
            lab = lt.site_label(sid if sid >= 0 else nid) if (sid >= 0 or nid >= 0) else 'NO_SITE'
            src = 'computed'
        if cat == 'b_no_site' and not lab.startswith('('): lab = '(near ' + lab + ')'
        errs.append(dict(kind='fa', frame=fid, session=s, y=y, x=x, half=np.nan, cls='', score=sc, box=-1,
                         site=lab, category=cat, at=at, border=min(y, x, H - 1 - y, W - 1 - x), best=np.nan,
                         pt=i, src=src))

rep = open(f'{OUT}/reproduction.txt', 'w')
rep.write(f'totals AP missed {tot[0]}, AT missed {tot[1]}, false {tot[2]}; frames differing from errors_by_frame.csv: {len(diff)}\n')
for d in diff: rep.write(f'{d}\n')
rep.write(f"false answers categorised from account tsv: {sum(e.get('src')=='account' for e in errs)}, computed: {sum(e.get('src')=='computed' for e in errs)}\n")
rep.close(); print(open(f'{OUT}/reproduction.txt').read())

# ---- errors.tsv
cols = ['kind', 'frame', 'session', 'y', 'x', 'half_size', 'class', 'score', 'site_label', 'category', 'frame_at_size', 'dist_border', 'best_score_near_box']
with open(f'{OUT}/errors.tsv', 'w') as f:
    f.write('\t'.join(cols) + '\n')
    for e in errs:
        f.write('\t'.join([e['kind'], e['frame'], e['session'], f"{e['y']:.1f}", f"{e['x']:.1f}",
                           '' if np.isnan(e['half']) else f"{e['half']:.2f}", e['cls'],
                           '' if np.isnan(e['score']) else f"{e['score']:.3f}", e['site'], e['category'],
                           f"{e['at']:.2f}", f"{e['border']:.1f}", '' if np.isnan(e['best']) else f"{e['best']:.3f}"]) + '\n')

# ---- tiles
T = 170; CAP = 30; GAP = 4
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
IMG = {}
def imgs(fid):
    if fid not in IMG:
        IMG.clear(); IMG[fid] = (np.load(f'{ROOT}/data/{fid}/rgb.npy'), np.load(f'{ROOT}/data/{fid}/lwir.npy'))
    return IMG[fid]

def crop(a, cy, cx, hw):
    out = np.zeros((2 * hw + 1, 2 * hw + 1, 3), np.uint8)
    y0, x0 = cy - hw, cx - hw
    ys, xs = max(0, y0), max(0, x0); ye, xe = min(H, cy + hw + 1), min(W, cx + hw + 1)
    if ye > ys and xe > xs: out[ys - y0:ye - y0, xs - x0:xe - x0] = a[ys:ye, xs:xe]
    return out

def tile(e):
    fid = e['frame']; d = F[fid]; rgb, lw = imgs(fid)
    at = e['at'] if np.isfinite(e['at']) else 40
    hw = int(max(20, round(1.25 * at))); cy, cx = int(round(e['y'])), int(round(e['x']))
    wy0, wx0 = cy - hw, cx - hw; s = T / (2 * hw + 1)
    P = lambda v, o: (v - o + 0.5) * s          # pixel centre -> tile coordinate
    ims = [Image.fromarray(crop(a, cy, cx, hw)).resize((T, T), Image.BICUBIC) for a in (rgb, lw)]
    for li, im in enumerate(ims):
        dr = ImageDraw.Draw(im)
        for j, b in enumerate(d['boxes']):
            r = [(b[1] - wx0) * s, (b[0] - wy0) * s, (b[3] + 1 - wx0) * s, (b[2] + 1 - wy0) * s]
            if r[2] < 0 or r[3] < 0 or r[0] > T or r[1] > T: continue
            if j == e['box']: col = (255, 0, 0) if e['kind'] != 'found' else (255, 255, 255)
            else: col = (255, 255, 255) if d['pt'][j] >= 0 else (255, 0, 0)
            dr.rectangle(r, outline=col, width=1)
        for i, (y, x, sc) in enumerate(d['ans']):
            if e['kind'] == 'fa' and i == e['pt']: continue
            u, v = P(x, wx0), P(y, wy0)
            if -3 <= u <= T + 3 and -3 <= v <= T + 3:
                dr.line([u - 3, v, u + 3, v], fill=(0, 255, 0)); dr.line([u, v - 3, u, v + 3], fill=(0, 255, 0))
        if e['kind'] == 'fa':
            u, v = P(e['x'], wx0), P(e['y'], wy0)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                dr.line([u + 6 * dx, v + 6 * dy, u + 12 * dx, v + 12 * dy], fill=(255, 0, 255), width=1)
        if li == 1:
            for sv in lt.sites_in_view(fid):
                if sv['boxed']: continue
                u, v = P(sv['x'], wx0), P(sv['y'], wy0)
                if 0 <= u <= T and 0 <= v <= T: dr.ellipse([u - 3, v - 3, u + 3, v + 3], outline=(0, 255, 255))
    t = Image.new('RGB', (2 * T + GAP, CAP + T), (40, 40, 40))
    t.paste(ims[0], (0, CAP)); t.paste(ims[1], (T + GAP, CAP))
    dr = ImageDraw.Draw(t); si = e['session'][0].upper()
    if e['kind'] == 'fa':
        l1 = f"{fid} {si} fa score={e['score']:.2f}"; l2 = f"{e['site']} / {e['category']}  AT={at:.1f}"
    else:
        l1 = f"{fid} {si} {e['kind']} {e['cls']} hs={e['half']:.1f}" + (f" sc={e['score']:.2f}" if e['kind'] == 'found' else '')
        l2 = f"{e['site']}  best={e['best']:.2f}  AT={at:.1f}"
    dr.text((3, 2), l1, fill=(255, 255, 255), font=font); dr.text((3, 16), l2, fill=(255, 255, 255), font=font)
    return t

def sheets(lst, prefix, idx, maxsheets=None):
    n = 16; pages = [lst[i:i + n] for i in range(0, len(lst), n)]
    if maxsheets: pages = pages[:maxsheets]
    tw, th = 2 * T + GAP, CAP + T
    for p, page in enumerate(pages, 1):
        sh = Image.new('RGB', (4 * tw + 5 * 8, 4 * th + 5 * 8), (0, 0, 0))
        for k, e in enumerate(page):
            sh.paste(tile(e), (8 + (k % 4) * (tw + 8), 8 + (k // 4) * (th + 8)))
            idx.write(f"{prefix}_{p:02d}.png\t{k // 4 + 1},{k % 4 + 1}\t{e['frame']}\t{e['kind']}\t{e['site']}\t{e.get('category','')}\n")
        sh.save(f'{OUT}/{prefix}_{p:02d}.png')
    return len(pages)

def SK(l):
    l = l.replace('(near ', '').strip(')'); a, _, b = l.partition(':')
    return (a, int(b) if b.isdigit() else -1)
SO = {'morning': 0, 'noon': 1, 'afternoon': 2}
CO = lambda c: 0 if c.startswith('a_unboxed') else {'b_no_site': 1, 'c_unregistered': 2, 'a0_boxed_site': 3}.get(c, 4)
misses = sorted([e for e in errs if e['kind'] != 'fa'], key=lambda e: (SO[e['session']], SK(e['site']), e['frame']))
fas = sorted([e for e in errs if e['kind'] == 'fa'], key=lambda e: (CO(e['category']), e['category'], SK(e['site']), e['frame']))
low = sorted(found, key=lambda e: e['score'])[:32]
idx = open(f'{OUT}/index.txt', 'w'); idx.write('sheet\trow,col\tframe\tkind\tsite\tcategory\n')
nm = sheets(misses, 'miss', idx); nf = sheets(fas, 'fa', idx); nl = sheets(low, 'found_lowmargin', idx, 2)
idx.close()
print(f'misses {len(misses)} -> {nm} sheets; fa {len(fas)} -> {nf} sheets; lowmargin {len(low)} -> {nl} sheets')
