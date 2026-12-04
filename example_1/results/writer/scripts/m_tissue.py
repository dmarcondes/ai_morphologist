"""H3: do the object scores keep their stated bounds on tissue?

    python3 writer/scripts/m_tissue.py <runs_dir> <out_txt>
    (runs_dir = writer/work/runs/lab, out_txt = writer/work/m_tissue.txt)

Reads <runs_dir>/wNN/internals.pkl (o, S, ib, geo, pl per image) and <runs_dir>/wNN/<image>.npz (mc), and the paint
(mc_mask) and target regions (region_mask) in data/. Paint marks calcium but some calcium is unpainted, so counts away
from paint are upper estimates of the tissue counts.

Away from paint: the object's place o[:, :2] (and, for a body, every pixel of the bounding box ey0..ey1, ex0..ex1 of
the extent of its main body, if those columns are in <runs_dir>/columns.json MB; else its place pl['c']) is more than 8 px from every painted pixel.
(a) fine objects (ib < 0) away from paint per image with S >= 0, ln 7, 4, vs the bound 6 exp(-s);
(b) bodies (ib >= 0) away from paint: all, S >= ln 7, and S_G (sharpest of its bodies) >= ln 7;
(c) the per-image sharpness null geo['gfit'] = (N, b, gmin): quantiles, N < 30, b at the floor 0.25;
(d) answered calcifications (mc score >= ln 7) per image: all, at paint (<= 6 px), away (> 6 px); members promoted by groups.
Image sets: R0 recent images of women without target regions, P0 their priors, RT recent images of women with targets
(objects outside the target regions only: place not in region_mask), PT their priors, NP all images of women with no paint
in any image. mean +- s.e. over images, and s.e. over women (s.e. of the per-woman means)."""
import sys, os, glob, pickle, math, json
import numpy as np
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')
L7 = math.log(7.0); D_AWAY = 8.0; D_AT = 6.0


def at(dist, y, x):
    yy = np.clip(np.rint(y).astype(int), 0, dist.shape[0]-1); xx = np.clip(np.rint(x).astype(int), 0, dist.shape[1]-1)
    return dist[yy, xx], yy, xx


def main():
    runs, outp = sys.argv[1], sys.argv[2]
    cols = json.load(open(os.path.join(runs, 'columns.json')))      # column names of o and geo['bodies'] of this runs directory
    B = {c: i for i, c in enumerate(cols['MB'])}                    # of o only y, x = o[:, :2] are used
    has_ext = all(c in B for c in ('ey0', 'ey1', 'ex0', 'ex1'))
    rec = []          # one dict per image
    gf = []
    checks = dict(nobj_body=0, nmain=0, minSG=np.inf, mc_len_mismatch=0, mc_S_lower=0)
    for wd in sorted(glob.glob(os.path.join(runs, 'w*'))):
        w = os.path.basename(wd); I = pickle.load(open(os.path.join(wd, 'internals.pkl'), 'rb'))
        tg = {}
        for n in NAMES:
            z = np.load(os.path.join(ROOT, 'data', w, n+'_target.npz')); tg[n] = (z['mc_mask'], z['region_mask'])
        has_t = any(tg[n][1].any() for n in NAMES if 'recent' in n)
        no_paint = not any(tg[n][0].any() for n in NAMES)
        for n in NAMES:
            if n not in I: continue
            r = I[n]; o, S, ib, geo = r['o'], r['S'], r['ib'], r['geo']; T = geo['bodies']
            paint, reg = tg[n]
            dist = ndi.distance_transform_edt(~paint) if paint.any() else np.full(paint.shape, np.inf)
            gf.append(geo['gfit'][:2])
            d, yy, xx = at(dist, o[:, 0], o[:, 1])
            away = d > D_AWAY
            if has_ext:
                for i in np.nonzero(ib >= 0)[0]:
                    if not away[i]: continue
                    t = T[ib[i]]
                    y0, y1, x0, x1 = (int(t[B[c]]) for c in ('ey0', 'ey1', 'ex0', 'ex1'))
                    y0, x0 = max(y0, 0), max(x0, 0)
                    away[i] = dist[y0:y1+1, x0:x1+1].min() > D_AWAY
            else:
                d2, _, _ = at(dist, r['pl']['c'][:, 0], r['pl']['c'][:, 1]); away &= d2 > D_AWAY
            outside = ~reg[yy, xx]
            SG = np.full(len(o), -np.inf)
            if len(T):
                main_ = T[:, B['main']].astype(int)
                checks['nmain'] += int((main_ == T[:, B['id']].astype(int)).sum()); checks['minSG'] = min(checks['minSG'], T[:, B['S']].min())
                sgm = np.full(len(T), -np.inf); np.maximum.at(sgm, main_-1, T[:, B['S']])
                SG[ib >= 0] = sgm[ib[ib >= 0]]
            checks['nobj_body'] += int((ib >= 0).sum())
            z = np.load(os.path.join(wd, n+'.npz')); mc = z['mc']; thr = float(z['mc_threshold'])
            if len(mc) != len(o) or (len(mc) and np.abs(mc[:, :2]-o[:, :2]).max() > 1e-6):
                checks['mc_len_mismatch'] += 1; continue
            checks['mc_S_lower'] += int((mc[:, 2] < S-1e-9).sum())
            dm, _, _ = at(dist, mc[:, 0], mc[:, 1])
            ans = mc[:, 2] >= thr; prom = ans & (S < thr)
            sel = away & (outside if 'recent' in n else True)
            fine = ib < 0; bod = ib >= 0
            rec.append(dict(w=w, n=n, recent='recent' in n, has_t=has_t, no_paint=no_paint,
                            f0=int((sel & fine & (S >= 0)).sum()), f7=int((sel & fine & (S >= L7)).sum()),
                            f4=int((sel & fine & (S >= 4)).sum()),
                            ball=int((sel & bod).sum()), b7=int((sel & bod & (S >= L7)).sum()), bg7=int((sel & bod & (SG >= L7)).sum()),
                            ball_all=int(bod.sum()),
                            mall=int(ans.sum()), mat=int((ans & (dm <= D_AT)).sum()), maway=int((ans & (dm > D_AT)).sum()),
                            pr=int(prom.sum()), prat=int((prom & (dm <= D_AT)).sum()),
                            prfine=int((prom & fine).sum()), mfine=int((ans & fine).sum()), mbody=int((ans & bod).sum())))
    sets = [('R0 recent, women w/o targets', lambda r: r['recent'] and not r['has_t']),
            ('P0 prior,  women w/o targets', lambda r: (not r['recent']) and not r['has_t']),
            ('RT recent, women w/ targets (outside regions)', lambda r: r['recent'] and r['has_t']),
            ('PT prior,  women w/ targets', lambda r: (not r['recent']) and r['has_t']),
            ('NP women with no paint at all', lambda r: r['no_paint']),
            ('ALL images', lambda r: True)]
    L = []; P = L.append

    def ms(rs, k):
        v = np.array([r[k] for r in rs], float); ws = sorted({r['w'] for r in rs})
        wm = np.array([np.mean([r[k] for r in rs if r['w'] == w]) for w in ws])
        se_i = v.std(ddof=1)/math.sqrt(len(v)) if len(v) > 1 else np.nan
        se_w = wm.std(ddof=1)/math.sqrt(len(wm)) if len(wm) > 1 else np.nan
        return f'{v.mean():6.3f} +-{se_i:5.3f} (w {se_w:5.3f})'

    P(f'm_tissue.py  runs={runs}  images={len(rec)}  away = >{D_AWAY:g} px from paint (body: whole extent bbox: {has_ext})')
    P('cells: mean per image +- s.e. over images (w: s.e. over women)')
    P(f'women without any paint: {sorted({r["w"] for r in rec if r["no_paint"]})} '
      f'({sum(r["no_paint"] for r in rec)} images); women with targets: {len({r["w"] for r in rec if r["has_t"]})}, without: {len({r["w"] for r in rec if not r["has_t"]})}')
    P('')
    P(f'(a) fine objects (ib<0) away from paint   bound 6exp(-s): s=0 {6:.3f}  s=ln7 {6/7:.3f}  s=4 {6*math.exp(-4):.3f}')
    P(f'{"set":46s} {"img":>3s}  {"S>=0":28s} {"S>=ln7":28s} {"S>=4":28s}')
    for nm, f in sets:
        rs = [r for r in rec if f(r)]
        P(f'{nm:46s} {len(rs):3d}  {ms(rs, "f0"):28s} {ms(rs, "f7"):28s} {ms(rs, "f4"):28s}')
    P('')
    P(f'(b) bodies (ib>=0) away from paint (claim: <= 1 per image).  checks: objects with ib>=0 = {checks["nobj_body"]}, '
      f'main bodies = {checks["nmain"]}, min S_G in body tables = {checks["minSG"]:.3f}')
    P('    all = every object with a body (each body in geo[bodies] has S_G >= 0); S>=ln7 = object score; SG>=ln7 = sharpest of its bodies')
    P('    last column: all bodies, any place (not restricted to away from paint nor to outside target regions)')
    P(f'{"set":46s} {"img":>3s}  {"all":28s} {"S>=ln7":28s} {"SG>=ln7":28s} {"all, any place":28s}')
    for nm, f in sets:
        rs = [r for r in rec if f(r)]
        P(f'{nm:46s} {len(rs):3d}  {ms(rs, "ball"):28s} {ms(rs, "b7"):28s} {ms(rs, "bg7"):28s} {ms(rs, "ball_all"):28s}')
    P('')
    g = np.array(gf, float); N, b = g[:, 0], g[:, 1]; qs = [0, 5, 25, 50, 75, 95, 100]
    P(f'(c) sharpness null geo[gfit] over {len(g)} images, quantiles {qs} %')
    P('    N: ' + ' '.join(f'{v:.0f}' for v in np.percentile(N, qs)))
    P('    b: ' + ' '.join(f'{v:.3f}' for v in np.percentile(b, qs)))
    P(f'    images with N < 30 (b = 0.5): {int((N < 30).sum())};  b at floor 0.25: {int(np.isclose(b, 0.25).sum())};  '
      f'gmin = G0 + b ln N quantiles: ' + ' '.join(f'{v:.2f}' for v in np.percentile(g[:, 1]*np.log(np.maximum(N, 1))+3.0, qs)))
    P('')
    P(f'(d) answered calcifications (mc score >= ln 7) per image; at paint = <= {D_AT:g} px, away = > {D_AT:g} px. '
      f'mc rows = o rows in {len(rec)} images (mismatch {checks["mc_len_mismatch"]}); mc score < S: {checks["mc_S_lower"]}')
    P('    (d) counts all objects of each image, inside target regions included')
    P(f'{"set":46s} {"img":>3s}  {"all":28s} {"at paint":28s} {"away":28s} {"promoted":28s}')
    for nm, f in sets:
        rs = [r for r in rec if f(r)]
        P(f'{nm:46s} {len(rs):3d}  {ms(rs, "mall"):28s} {ms(rs, "mat"):28s} {ms(rs, "maway"):28s} {ms(rs, "pr"):28s}')
    tot = {k: sum(r[k] for r in rec) for k in ('mall', 'mat', 'maway', 'pr', 'prat', 'prfine', 'mfine', 'mbody')}
    P(f'    totals: answered {tot["mall"]} (fine {tot["mfine"]}, body {tot["mbody"]}), at paint {tot["mat"]}, away {tot["maway"]}; '
      f'promoted (mc >= ln7, own S < ln7) {tot["pr"]} (fine {tot["prfine"]}), at paint {tot["prat"]} '
      f'= {tot["prat"]/max(tot["pr"], 1):.3f}; non-promoted answered at paint {tot["mat"]-tot["prat"]}/{tot["mall"]-tot["pr"]} '
      f'= {(tot["mat"]-tot["prat"])/max(tot["mall"]-tot["pr"], 1):.3f}')
    open(outp, 'w').write('\n'.join(L)+'\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
