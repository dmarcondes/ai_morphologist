"""Field, crop, skin/border bands and zone of the frozen operator at octave 0, against the paint and the target regions.

    python3 -B writer/scripts/m_field.py [<operator_dir> [<data_dir> [<runs_dir> [<out_txt>]]]]
    defaults: writer/work/tmp_m_field/op (a copy of writer/operator), data, writer/work/runs/final, writer/work/m_field.txt
    (run with NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; 2 worker processes)

What is called / replicated (operator file detect.py of <operator_dir>):
- detect.field(a) and detect.breast_mask(a_field, px) are called as is, on a_field = a[r0:r1, c0:c1].astype(float32)
  exactly as detect.grains does (detect.py:142-144). The air value is recomputed with the line of detect.field (detect.py:34-35).
- detect._fit is called as in detect.grains (detect.py:148-150): q = 2**N_OCT = 16; working rectangle [y0,y1) x [x0,x1) of the field.
- distance to the breast edge d (mm): detect.py:156 replicated, k = 0: d = distance_transform_edt(pad(mm, 1, 'edge'))[1:-1,1:-1]*px,
  mm = M[y0:y1, x0:x1].
- skin band (no grain sought at octave 0): d < MARGIN_MM + W_SE*px (detect.py:161); border band: 5 px (W_SE) at each border
  of the working rectangle (detect.py:164); zone: d >= operator.D_ZONE = 6 mm.
- Outside the working rectangle d is undefined; there it is set to 0 (in the skin band, outside the zone) and the point counts in
  the border band. Outside the field a pixel is outside M.

Definitions
- side touched by M: M (field coordinates) has a pixel in the first/last row (top/bottom) or first/last column (left/right) of the field.
- chest side (only for the count "touched sides other than the chest side"): of left/right, the side whose field border column
  holds more pixels of M (ties: the side with more M pixels in the 64 columns next to it).
- trim on a side: field rows/columns between the working rectangle and the field border on that side (top y0, bottom H_f - y1,
  left x0, right W_f - x1).
- stroke: 8-connected component of mc_mask; centroid = mean (y, x) of its pixels, rounded; diameter = 2 sqrt(area/pi) px.
- target region: 8-connected component of region_mask (recent images); share outside M / share with d < 6 mm are pixel shares;
  distance from the centroid (mean of pixels, not rounded) to the field border = min(cy - r0, r1-1 - cy, cx - c0, c1-1 - cx) * px.
- (e) shares of mm.sum() (mask inside the working rectangle, octave 0).
- Check: on two images, the replicated off = (r0+y0, c0+x0), q = 16 px and d[8::16, 8::16] are compared with geo in
  <runs_dir>/wNN/internals.pkl; and for the octave-0 objects of the saved table o, the column dskin is compared with d at
  (y, x) - off (rows moved to their body site by particles.objects: best match in a 7x7 window) and it is checked
  that none has dskin in the skin band or (y, x) in the skin / border band.
Deterministic, no randomness.
"""
import sys, os, json, pickle
import numpy as np
from scipy import ndimage as ndi
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE); ROOT = os.path.dirname(WR)
OPDIR = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(WR, 'work', 'tmp_m_field', 'op')
DATA = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(ROOT, 'data')
RUNS = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else os.path.join(WR, 'work', 'runs', 'final')
OUT = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else os.path.join(WR, 'work', 'm_field.txt')
sys.path.insert(0, OPDIR)
import detect                                        # noqa: E402
D_ZONE = 6.0                                         # operator.py:37 (checked below against the source)
NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')
S8 = np.ones((3, 3), bool)
SIDES = ('top', 'bottom', 'left', 'right')


def geometry(a, px):
    """the operator's field, mask, working rectangle and octave-0 distance / bands."""
    r0, r1, c0, c1 = detect.field(a)
    hist = np.bincount(a[::8, ::8].ravel().astype(np.int64), minlength=4096); air = int(np.argmax(hist[:1000]))
    af = a[r0:r1, c0:c1].astype(np.float32)
    M = detect.breast_mask(af, px); ys, xs = np.nonzero(M)
    q = 2**detect.N_OCT; w = detect.W_SE
    y0, y1 = detect._fit(ys.min(), ys.max()+1, af.shape[0], q); x0, x1 = detect._fit(xs.min(), xs.max()+1, af.shape[1], q)
    mm = M[y0:y1, x0:x1]
    dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*1*px
    skin = dsk < detect.MARGIN_MM+w*1*px
    border = np.zeros(mm.shape, bool); border[:w] = True; border[:, :w] = True; border[-w:] = True; border[:, -w:] = True
    return dict(r0=r0, r1=r1, c0=c0, c1=c1, air=air, M=M, y0=y0, y1=y1, x0=x0, x1=x1, mm=mm, d=dsk, skin=skin, border=border)


def work(job):
    w, n = job
    a = np.load(os.path.join(DATA, w, n+'.npy')); meta = json.load(open(os.path.join(DATA, w, n+'.json')))
    px = float(meta['pixel_size_mm']); H, Wd = a.shape
    g = geometry(a, px); r0, r1, c0, c1 = g['r0'], g['r1'], g['c0'], g['c1']; M = g['M']; Hf, Wf = M.shape
    y0, y1, x0, x1 = g['y0'], g['y1'], g['x0'], g['x1']
    dead = dict(top=r0, bottom=H-r1, left=c0, right=Wd-c1)
    touch = dict(top=bool(M[0].any()), bottom=bool(M[-1].any()), left=bool(M[:, 0].any()), right=bool(M[:, -1].any()))
    nl, nr = int(M[:, 0].sum()), int(M[:, -1].sum())
    if nl == nr: nl, nr = int(M[:, :64].sum()), int(M[:, -64:].sum())
    chest = 'left' if nl > nr else 'right'
    trim = dict(top=y0, bottom=Hf-y1, left=x0, right=Wf-x1)
    lostM = int(M.sum()-g['mm'].sum())
    # full-image maps
    inM = np.zeros((H, Wd), bool); inM[r0:r1, c0:c1] = M
    D = np.zeros((H, Wd), np.float64); D[r0+y0:r0+y1, c0+x0:c0+x1] = g['d']
    SK = np.ones((H, Wd), bool); SK[r0+y0:r0+y1, c0+x0:c0+x1] = g['skin']
    OR = np.ones((H, Wd), bool); OR[r0+y0:r0+y1, c0+x0:c0+x1] = False             # outside the working rectangle
    BO = np.ones((H, Wd), bool); BO[r0+y0:r0+y1, c0+x0:c0+x1] = g['border']
    t = np.load(os.path.join(DATA, w, n+'_target.npz'))
    lab, ns = ndi.label(t['mc_mask'], structure=S8); st = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        yy, xx = np.nonzero(lab[sl] == i+1); yy = yy+sl[0].start; xx = xx+sl[1].start
        cy, cx = int(np.rint(yy.mean())), int(np.rint(xx.mean()))
        out = ~inM[yy, xx]
        st.append((2*np.sqrt(len(yy)/np.pi)*px, bool(out.any()), bool(out.all()), bool(SK[cy, cx]), bool(BO[cy, cx]),
                   bool(D[cy, cx] < D_ZONE), float(D[cy, cx]), cy, cx, bool(OR[cy, cx])))
    rg = []
    if 'recent' in n:
        labr, nrg = ndi.label(t['region_mask'], structure=S8)
        for i in range(nrg):
            yy, xx = np.nonzero(labr == i+1); cy, cx = yy.mean(), xx.mean()
            db = min(cy-r0, r1-1-cy, cx-c0, c1-1-cx)*px
            rg.append((i+1, len(yy)*px*px, float((~inM[yy, xx]).mean()), int((~inM[yy, xx]).sum()), float((D[yy, xx] < D_ZONE).mean()), db,
                       float(D[int(np.rint(cy)), int(np.rint(cx))]), cy, cx))
    mm = g['mm']; A = mm.sum()
    e = (float((mm & g['skin']).sum()/A), float((mm & (g['skin'] | g['border'])).sum()/A), float((g['d'] >= D_ZONE).sum()/A))
    return dict(w=w, n=n, px=px, shape=(H, Wd), field=(r0, r1, c0, c1), dead=dead, air=g['air'], touch=touch, chest=chest,
                trim=trim, rect=(y0, y1, x0, x1), lostM=lostM, nmc=len(t['mc']), strokes=st, regions=rg, e=e,
                dgrid=g['d'][detect.GRID//2::detect.GRID, detect.GRID//2::detect.GRID].astype(np.float32),
                **({k: g[k] for k in ('skin', 'border', 'd')} if (w, n) in CHECK else {}))


CHECK = (('w01', 'CC_recent'), ('w07', 'MLO_prior'))


def check(r, P):
    """compare with the saved run's geo and octave-0 objects."""
    it = pickle.load(open(os.path.join(RUNS, r['w'], 'internals.pkl'), 'rb'))[r['n']]; geo = it['geo']
    cols = json.load(open(os.path.join(RUNS, 'columns.json')))['COLS']; C = {c: i for i, c in enumerate(cols)}
    r0, r1, c0, c1 = r['field']; y0, y1, x0, x1 = r['rect']; off = (int(r0+y0), int(c0+x0))
    P(f"  {r['w']} {r['n']}: off mine {off} saved {tuple(int(v) for v in geo['off'])}; q mine {detect.GRID*r['px']:.4f} saved {geo['q']:.4f}; "
      f"d grid shape mine {r['dgrid'].shape} saved {geo['d'].shape}; max |d_mine - d_saved| = "
      f"{np.abs(r['dgrid']-geo['d']).max() if r['dgrid'].shape == geo['d'].shape else float('nan'):.2e} mm")
    o = it['o']; s = o[:, C['oct']] == 0; yy = np.rint(o[s, C['y']]-off[0]).astype(int); xx = np.rint(o[s, C['x']]-off[1]).astype(int)
    ds = o[s, C['dskin']]; ex = np.abs(ds-r['d'][yy, xx]) < 1e-5
    # rows whose (y, x) was moved to the body site (particles.objects) keep dskin of the grain peak: search a 7x7 window
    Hh, Ww = r['d'].shape; best = np.full(len(ds), np.inf)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            best = np.minimum(best, np.abs(ds-r['d'][np.clip(yy+dy, 0, Hh-1), np.clip(xx+dx, 0, Ww-1)]))
    P(f"    octave-0 objects in saved o: {s.sum()}; dskin = d_mine at (y,x) (|diff| < 1e-5) for {ex.sum()}; for the others "
      f"(position moved to the body site) max over objects of min |dskin - d_mine| in a 7x7 window = {best[~ex].max() if (~ex).any() else 0:.2e} mm; "
      f"min dskin = {ds.min():.4f} mm (skin band limit {detect.MARGIN_MM+detect.W_SE*r['px']:.4f}); "
      f"(y,x) in my skin band: {int(r['skin'][yy, xx].sum())}, in my border band: {int(r['border'][yy, xx].sum())}")


def main():
    src = open(os.path.join(OPDIR, 'operator.py')).read()
    assert 'D_ZONE = 6.0' in src
    jobs = [(f'w{i:02d}', n) for i in range(1, 39) for n in NAMES if os.path.exists(os.path.join(DATA, f'w{i:02d}', n+'.npy'))]
    with Pool(2) as pool:
        R = pool.map(work, jobs, chunksize=1)
    lines = []

    def P(s=''):
        lines.append(s); print(s, flush=True)
    P(f'm_field: operator {OPDIR}, data {DATA}, runs {RUNS}; {len(R)} images')
    P(f'constants: MARGIN_MM={detect.MARGIN_MM} W_SE={detect.W_SE} q=2**N_OCT={2**detect.N_OCT} GRID={detect.GRID} D_ZONE={D_ZONE}')
    P('\nCheck against the saved run (replicated off, q, d on the 16-px grid; octave-0 objects vs replicated d and bands)')
    for r in R:
        if (r['w'], r['n']) in CHECK: check(r, P)

    P('\n(a) Field')
    for sd in SIDES:
        v = np.array([r['dead'][sd] for r in R])
        P(f'  dead {sd:6s}: images with > 0 removed: {(v > 0).sum():3d}; removed (when > 0) min/median/max = '
          + (f'{v[v > 0].min()}/{np.median(v[v > 0]):.0f}/{v[v > 0].max()}' if (v > 0).any() else '-'))
    P('  images with dead rows/cols removed on how many sides: ' + str({k: int(sum(sum(r['dead'][s] > 0 for s in SIDES) == k for r in R)) for k in range(5)}))
    air = np.array([r['air'] for r in R]); P(f'  air value min/median/max over images: {air.min()}/{np.median(air):.1f}/{air.max()}')
    for sd in SIDES:
        P(f'  M touches field border {sd:6s}: {sum(r["touch"][sd] for r in R):3d} images')
    P('  images by number of touched sides: ' + str({k: int(sum(sum(r['touch'].values()) == k for r in R)) for k in range(5)}))
    P('  chest side (left/right with more M on the border column): ' + str({s: sum(r['chest'] == s for r in R) for s in ('left', 'right')})
      + f"; chest side touched in {sum(r['touch'][r['chest']] for r in R)} images")
    P('  images by number of touched sides other than the chest side: '
      + str({k: int(sum(sum(r['touch'][s] for s in SIDES if s != r['chest']) == k for r in R)) for k in range(4)}))
    for r in R:
        o = [s for s in SIDES if s != r['chest'] and r['touch'][s]]
        if o: P(f"    {r['w']} {r['n']:10s} chest {r['chest']:5s} touched non-chest sides {o}")

    P('\n(b) Trim by _fit (field rows/cols outside the working rectangle) on sides that M touches')
    tt = []
    for r in R:
        for sd in SIDES:
            if r['touch'][sd]: tt.append((r['w'], r['n'], sd, r['trim'][sd]))
    tv = np.array([t[3] for t in tt])
    P(f'  (image, touched side) pairs: {len(tt)}; with trim > 0: {(tv > 0).sum()}; trim values histogram: '
      + str({int(k): int((tv == k).sum()) for k in np.unique(tv)}))
    for sd in SIDES:
        v = np.array([t[3] for t in tt if t[2] == sd]); P(f'    {sd:6s}: touched {len(v):3d}, trim > 0 in {(v > 0).sum():3d}, max {v.max() if len(v) else 0}')
    imgs = {(t[0], t[1]) for t in tt if t[3] > 0}
    P(f'  images with trim > 0 on at least one touched side: {len(imgs)} of {len(R)}; max trim on a touched side: {tv.max()}')
    lm = np.array([r['lostM'] for r in R])
    P(f'  M pixels outside the working rectangle: images with > 0: {(lm > 0).sum()}; max {lm.max()} px; total {lm.sum()} px')
    P('  per image: woman image trim(top,bottom,left,right) touched sides lostM_px')
    for r in R:
        P(f"    {r['w']} {r['n']:10s} {tuple(r['trim'][s] for s in SIDES)} {''.join(s[0] for s in SIDES if r['touch'][s]) or '-':4s} {r['lostM']}")

    P('\n(c) Paint (strokes = 8-connected components of mc_mask) against M and the bands')
    P(f"  mc rows in targets: recent {sum(r['nmc'] for r in R if 'recent' in r['n'])}, prior {sum(r['nmc'] for r in R if 'prior' in r['n'])}")
    keys = ['(i) any px outside M', '(ii) all px outside M', '(iii) centroid in skin band', '(iv) centroid in border band/outside rect',
            '(v) centroid d < 6 mm']
    for rnd in ('recent', 'prior', 'all'):
        for big in (False, True):
            S = np.array([s[:6] for r in R if rnd in (r['n'].split('_')[1], 'all') for s in r['strokes'] if (not big or s[0] >= 0.3)], float).reshape(-1, 6)
            O = np.array([s[9] for r in R if rnd in (r['n'].split('_')[1], 'all') for s in r['strokes'] if (not big or s[0] >= 0.3)], bool)
            P(f"  {rnd:6s} {'diam >= 0.3 mm' if big else 'all strokes   '}: n = {len(S):4d}; " + '; '.join(f'{k} {int(S[:, j+1].sum())}' for j, k in enumerate(keys))
              + f'; centroid outside the working rectangle {int(O.sum())} (counted in iii, iv, v); (iii) inside the rectangle {int((S[:, 3].astype(bool) & ~O).sum())}; (v) inside the rectangle {int((S[:, 5].astype(bool) & ~O).sum())}')
    for j, k in ((3, '(iii) skin band'), (4, '(iv) border band')):
        c = sorted(((sum(s[j] for s in r['strokes']), sum(s[j] for s in r['strokes'] if s[0] >= 0.3), len(r['strokes']), r['w'], r['n']) for r in R), reverse=True)
        P(f'  images with most strokes in {k} (count, of which diam>=0.3, strokes in image): '
          + ', '.join(f'{x[3]} {x[4]} {x[0]} ({x[1]}, {x[2]})' for x in c[:8] if x[0] > 0))
    P('  strokes in (iii), (iv) or (v): woman image cy cx diam_mm d_mm(0 = outside rect) skin border zone<6 outside_rect outM_any outM_all')
    for r in R:
        for s in r['strokes']:
            if s[3] or s[4] or s[5]:
                P(f"    {r['w']} {r['n']:10s} {s[7]:5d} {s[8]:5d} {s[0]:.3f} {s[6]:.2f} {int(s[3])} {int(s[4])} {int(s[5])} {int(s[9])} {int(s[1])} {int(s[2])}")

    P('\n(d) Target regions (8-connected components of region_mask, recent images)')
    P('  woman image k area_mm2 share_outM px_outM share_d<6 dist_centroid_field_border_mm d_centroid_mm cy cx')
    RG = []
    for r in R:
        for g in r['regions']:
            RG.append(g); P(f"    {r['w']} {r['n']:10s} {g[0]} {g[1]:7.1f} {g[2]:.5f} {g[3]:4d} {g[4]:.3f} {g[5]:6.1f} {g[6]:6.2f} {g[7]:7.1f} {g[8]:7.1f}")
    G = np.array([g[1:3]+g[4:7] for g in RG])
    P(f'  regions: {len(RG)}; centroid d < 6 mm: {(G[:, 4] < D_ZONE).sum()}; > 10 % of area at d < 6 mm: {(G[:, 2] > 0.10).sum()}; '
      f'any area outside M: {(G[:, 1] > 0).sum()} (max share {G[:, 1].max():.5f}, max {max(g[3] for g in RG)} px); min centroid distance to field border {G[:, 3].min():.1f} mm; '
      f'min centroid d {G[:, 4].min():.2f} mm')

    P('\n(e) Share of the mask area (octave 0, inside the working rectangle)')
    E = np.array([r['e'] for r in R])
    for j, k in enumerate(('skin band (iii)', 'skin or border band', 'zone d >= 6 mm')):
        P(f'  {k:20s}: median {np.median(E[:, j]):.3f}, range {E[:, j].min():.3f} .. {E[:, j].max():.3f}')
    open(OUT, 'w').write('\n'.join(lines)+'\n')


if __name__ == '__main__':
    main()
