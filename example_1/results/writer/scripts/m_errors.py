"""H8: factual table of every error of the final operator on the 38 training women, with what the operator's own tables say
happened to each region.

    python3 -B writer/scripts/m_errors.py [<runs_dir> [<operator_dir> [<out_txt> [<out_csv>]]]]
    defaults: writer/work/runs/final  writer/operator  writer/work/m_errors.txt  writer/work/m_errors.csv

Inputs: <runs_dir>/wNN/<image>.npz (outputs), <runs_dir>/wNN/internals.pkl (run_one.py), <runs_dir>/columns.json, data/wNN/*.
The operator directory is copied to writer/work/tmp_m_errors/op/ and imported from the copy (replay.load_operator).

Method.
- Matching of answer regions to target regions and the four counts: writer/scripts/evaluate.py (evaluate(), summary(); label
  numbers of the target regions = ndi.label(region_mask, 3x3) as in evaluate.image_errors).
- What happened to each single-image group: the back end of the operator (operator.answer, recent exam, with the time rules) is
  re-run from the saved tables exactly as replay.py does (operator's own functions, the saved groups); views.pairs is wrapped
  only to record its arguments and results (the candidates of each image after the time rules, the pair scores and f).
  The replay is checked against the saved outputs (region scores) and the saved LOG / DISMISSED (printed).
  Answer region k of an image = the k-th entry of the operator's list of answers (order of region_scores).
  Fate of a group: 'stable' / 'old' (DISMISSED, frame rules, exams not registered), 'registered: unchanged' (LOG groups,
  P_e <= ALPHA_E and P_c > 1/2), else a candidate with final = max(score - log10 4, selected pair score - log10 2); below 0:
  'below the single-image threshold' (with the best pair score if any).
  For the surviving groups of unregistered images the numbers of the two frame rules are recomputed by the operator's
  functions with the operator's arguments (temporal.stable's prior groups within TOL_T, temporal.constellation).
- Distances: to paint = Euclidean distance (px) from the object's (y, x) to the nearest pixel of mc_mask of the same image;
  to the breast edge: objects: column dskin of o; regions: geo['d'] (coarse grid, pitch 16 px) at the cells of the region;
  to the field border: the live field of detect.field(image) (operator's function), rectangle distance.
  Chest side = the vertical border of the field on the side temporal.nipple calls the chest.
- Calcification answers: rows of the output 'mc' with score >= mc_threshold.
No error counts are added together anywhere."""
import sys, os, glob, json, pickle, math, shutil
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import evaluate, replay                    # read only

NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'); RECENT = ('CC_recent', 'MLO_recent')
LN7 = math.log(7.0)
L = []


def P(*a):
    L.append(' '.join(str(x) for x in a))


def f2(x, n=2):
    if x is None: return '-'
    if isinstance(x, (float, np.floating)):
        if not np.isfinite(x): return str(x)
        return f'{x:.{n}f}'
    return str(x)


def g3(x):
    return '-' if x is None else (f'{x:.3g}' if np.isfinite(x) else str(x))


def load_op(opdir):
    tmp = os.path.join(ROOT, 'writer', 'work', 'tmp_m_errors', 'op'); os.makedirs(tmp, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(opdir, '*.py'))): shutil.copy(f, tmp)
    return replay.load_operator(tmp)


def build_res(z):
    res = {}
    for n in NAMES:
        if n not in z: continue
        r = z[n]; geo = r['geo']
        if len(r['o']) == 0:
            res[n] = dict(o=r['o'], S=np.zeros(0), alive=np.zeros(0, bool), regions=[], geo=geo, ib=np.zeros(0, np.int64), pl=None)
            continue
        pl = dict(r['pl']); pl['geo'] = geo
        res[n] = dict(o=r['o'], S=r['S'], alive=np.ones(len(r['o']), bool), regions=[dict(g) for g in r['regions']], geo=geo,
                      ib=r['ib'], pl=pl)
    return res


def near_region(mask, px, pts, dmm=2.0):
    """pts (n, 2) px -> distance (mm) to the region (0 inside), exact within dmm + margin, inf beyond the window."""
    ys, xs = np.nonzero(mask); m = int(dmm/px)+4
    y0, y1 = max(ys.min()-m, 0), min(ys.max()+m+1, mask.shape[0]); x0, x1 = max(xs.min()-m, 0), min(xs.max()+m+1, mask.shape[1])
    D = ndi.distance_transform_edt(~mask[y0:y1, x0:x1])*px
    out = np.full(len(pts), np.inf)
    for i, (y, x) in enumerate(np.asarray(pts, float).reshape(-1, 2)):
        iy, ix = int(round(y)), int(round(x))
        if y0 <= iy < y1 and x0 <= ix < x1: out[i] = D[iy-y0, ix-x0]
    return out


def dist_to_set(ys, xs, y, x):
    return float(np.sqrt(((ys-y)**2+(xs-x)**2).min()))


def grid_d(geo, px, y, x):
    q = geo['q']; off = geo['off']; d = geo['d']
    iy = np.clip(((np.asarray(y)-off[0]+0.5)*px/q).astype(int), 0, d.shape[0]-1)
    ix = np.clip(((np.asarray(x)-off[1]+0.5)*px/q).astype(int), 0, d.shape[1]-1)
    return d[iy, ix]


def rect_d(fld, y, x):
    r0, r1, c0, c1 = fld
    return np.minimum.reduce([np.asarray(y)-r0, r1-1-np.asarray(y), np.asarray(x)-c0, c1-1-np.asarray(x)])


def main():
    a = sys.argv[1:]
    runs = os.path.abspath(a[0]) if len(a) > 0 else os.path.join(ROOT, 'writer', 'work', 'runs', 'final')
    opdir = os.path.abspath(a[1]) if len(a) > 1 else os.path.join(ROOT, 'writer', 'operator')
    otxt = os.path.abspath(a[2]) if len(a) > 2 else os.path.join(ROOT, 'writer', 'work', 'm_errors.txt')
    ocsv = os.path.abspath(a[3]) if len(a) > 3 else os.path.join(ROOT, 'writer', 'work', 'm_errors.csv')
    op = load_op(opdir)
    temporal = sys.modules['temporal']; views = sys.modules['views']; detect = sys.modules['detect']
    cols = json.load(open(os.path.join(runs, 'columns.json'))); C = {c: i for i, c in enumerate(cols['COLS'])}
    rows = evaluate.evaluate(runs); summ = evaluate.summary(rows)
    women = [r['woman'] for r in rows]
    REC = []
    orig_pairs = views.pairs

    def wpairs(regsA, gA, regsB, gB, tol=views.TOL_V):
        out = orig_pairs(regsA, gA, regsB, gB, tol); det = []
        for i, j, sc in out:
            xa = views.nipple_distance(gA, regsA[i]['cy'], regsA[i]['cx']); xb = views.nipple_distance(gB, regsB[j]['cy'], regsB[j]['cx'])
            det.append((i, j, sc, max(views.band(gB, xa, tol), views.band(gA, xb, tol)), xa, xb))
        REC.append((regsA, regsB, det))
        return out
    views.pairs = wpairs
    lpair = math.log10(1/op.E_PAIR)

    csv = ['kind,woman,image,field,value']
    W = {}                                   # per woman data
    replay_ok = []; tm = []; rss = []
    mc_stats = dict(recent=[], prior=[]); mc_near = [0, 0]; mc_nopaint = []
    for w in women:
        z = pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))
        tm.append(float(z['time'])); rss.append(float(z['maxrss_mb']))
        meta = {n: json.load(open(os.path.join(ROOT, 'data', w, n+'.json'))) for n in NAMES if n in z}
        res = build_res(z)
        px = {n: float(meta[n]['pixel_size_mm']) for n in res}; vr = {n: op._view_round(n, meta[n]) for n in res}
        key = {vr[n]: n for n in res}
        op.LOG.clear(); op.DISMISSED.clear(); REC.clear()
        out = op.answer(res, px, vr, key, 'recent')
        names = [n for n in res if vr[n][1] == 'recent' and res[n] is not None]
        cand = {}; sel = {}; best_pair = {}
        if REC:
            regsA, regsB, det = REC[0]; cand[names[0]] = regsA; cand[names[1]] = regsB
            ua, ub = set(), set()
            for i, j, sc, f, xa, xb in sorted(det, key=lambda t: -t[2]):
                for gg, oth, nm in ((regsA[i], regsB[j], names[1]), (regsB[j], regsA[i], names[0])):
                    if id(gg) not in best_pair: best_pair[id(gg)] = (sc-lpair, f, nm, oth)
                if i in ua or j in ub: continue
                ua.add(i); ub.add(j)
                sel[id(regsA[i])] = (sc-lpair, f, names[1], regsB[j], xa, xb)
                sel[id(regsB[j])] = (sc-lpair, f, names[0], regsA[i], xb, xa)
        if len(REC) > 1: raise RuntimeError('more than one view pair')
        # check of the replay
        ok = True
        for n in RECENT:
            if n not in res: continue
            sv = np.load(os.path.join(runs, w, n+'.npz'))['region_scores']
            mine = np.array([g['final'] for g in out.get(n, [])])
            if len(sv) != len(mine) or not np.allclose(sv, mine, rtol=0, atol=1e-9): ok = False
            sl, ml = z['LOG'].get(n), op.LOG.get(n)
            if (sl is None) != (ml is None): ok = False
            elif sl is not None and (len(sl['groups']) != len(ml['groups']) or len(sl['new']) != len(ml['new'])): ok = False
            if len(z['DISMISSED'].get(n, [])) != len(op.DISMISSED.get(n, [])): ok = False
        replay_ok.append((w, ok))
        LOG = {k: v for k, v in op.LOG.items()}; DIS = {k: list(v) for k, v in op.DISMISSED.items()}
        imgs = {}
        for n in RECENT:
            if n not in res: continue
            tz = np.load(os.path.join(ROOT, 'data', w, n+'_target.npz'))
            tmask = tz['region_mask']; mcm = tz['mc_mask']
            tl, nt = ndi.label(tmask, structure=np.ones((3, 3)))
            arr = np.load(os.path.join(ROOT, 'data', w, n+'.npy'), mmap_mode='r')
            fld = detect.field(np.asarray(arr))
            py, pxs = np.nonzero(mcm); ptree = cKDTree(np.c_[py, pxs]) if len(py) else None
            imgs[n] = dict(tl=tl, nt=nt, mcm=mcm, fld=fld, ptree=ptree, ans=rows[women.index(w)]['detail'][n])
        # fate of every saved group of the recent images
        fate = {}
        cand_ids = {id(g): n for n in cand for g in cand[n]}
        for n in RECENT:
            if n not in res or res[n] is None: continue
            for gi, g in enumerate(z[n]['regions']):
                fz = dict(rule=None)
                for rule, cy, cx, sc in DIS.get(n, []):
                    if cy == g['cy'] and cx == g['cx'] and sc == g['score']: fz = dict(rule=rule)
                if fz['rule'] is None and n in LOG:
                    for cy, cx, sc, un, t in LOG[n]['groups']:
                        if cy == g['cy'] and cx == g['cx'] and sc == g['score']:
                            fz['t'] = t
                            if un: fz['rule'] = 'registered: unchanged'
                if fz['rule'] is None:
                    cg = [c for c in cand.get(n, []) if c['cy'] == g['cy'] and c['cx'] == g['cx'] and c['score'] == g['score']]
                    if cg:
                        c = cg[0]; fz['cand'] = c; fz['single'] = c['score']-math.log10(len(names)/op.E_SINGLE)
                        fz['sel'] = sel.get(id(c)); fz['best_pair'] = best_pair.get(id(c)); fz['final'] = c['final']
                        fz['rule'] = 'answered' if c['final'] >= op.REGION_THRESHOLD else 'below the single-image threshold'
                    else:
                        fz['rule'] = 'not found in the replay'
                fate[(n, gi)] = fz
        W[w] = dict(z=z, res=res, out=out, cand=cand, sel=sel, best_pair=best_pair, LOG=LOG, DIS=DIS, imgs=imgs, fate=fate,
                    px=px, names=names, cand_ids=cand_ids, key=key, vr=vr)
        # calcification answers (all images)
        for n in NAMES:
            if n not in res: continue
            oz = np.load(os.path.join(runs, w, n+'.npz')); mc = oz['mc']; thr = float(oz['mc_threshold'])
            mm = mc[mc[:, 2] >= thr] if len(mc) else np.zeros((0, 3))
            mcm = np.load(os.path.join(ROOT, 'data', w, n+'_target.npz'))['mc_mask']
            mc_stats['recent' if 'recent' in n else 'prior'].append(len(mm))
            py, pxs = np.nonzero(mcm)
            if len(py):
                if len(mm):
                    d, _ = cKDTree(np.c_[py, pxs]).query(mm[:, :2]); mc_near[0] += int((d <= 6).sum())
                mc_near[1] += len(mm)
            else:
                mc_near[1] += len(mm); mc_nopaint.append((w, n, len(mm)))

    def rule_of(w, n, g):
        """rule that produced answer g (an entry of out[n])."""
        D = W[w]
        if id(g) not in D['cand_ids']: return 'new body'
        single = g['score']-math.log10(len(D['names'])/op.E_SINGLE); s = D['sel'].get(id(g))
        if s is not None and s[0] > single and s[0] >= op.REGION_THRESHOLD: return 'pair'
        return 'single image alone'

    def group_line(w, n, g):
        return f"k={g['k']} r={f2(g['r'], 1)} mm s={f2(g['s'], 1)} score={f2(g['score'])}"

    def time_text(w, n, g):
        """time test numbers of a surviving group / new body."""
        D = W[w]; LOG = D['LOG']; z = D['z']
        reg = LOG.get(n, {}).get('reg') if n in LOG else None
        if n not in LOG: return 'no prior image: no time rule'
        s = f"registration NFA={g3(reg[0]) if reg else 'none (no landmarks)'}"
        if reg is not None and reg[0] <= temporal.EPS_GROUP:
            for cy, cx, sc, un, t in LOG[n]['groups']:
                if cy == g['cy'] and cx == g['cx'] and sc == g['score']:
                    s += (f"; registered rule: k={t['k']} nu={t['nu']} P_A={g3(t['pa'])} P_B={g3(t['pb'])} P_e={g3(t['pe'])} "
                          f"n_old={t['n_old']} n_new={t['n_new']} n_gone={t['n_gone']} pi={f2(t['pi'])} P_c={g3(t['pc'])} -> unchanged={un}")
            return s
        # frame rules: recompute their numbers with the operator's functions
        res = D['res']; pn = D['key'].get((D['vr'][n][0], 'prior')); pr = res.get(pn)
        if pr is None: return s+'; prior image without objects'
        fr = temporal.frame(res[n]['geo'], D['px'][n]); fp = temporal.frame(pr['geo'], D['px'][pn])
        if fr is None or fp is None: return s+'; no nipple frame'
        p = fr(g['cy'], g['cx']); near = [(q['score'], float(np.hypot(*(p-fp(q['cy'], q['cx']))))) for q in pr['regions']]
        near = [t for t in near if t[1] <= temporal.TOL_T]
        s += f"; frame rules: stable: prior groups within {temporal.TOL_T:.0f} mm: " + (', '.join(f'score {f2(a)} at {f2(b, 1)} mm' for a, b in near) or 'none')
        if len(pr['o']):
            pp = D['px'][pn]; sl = pr['alive'] & (pr['S'] >= op.S_GROUP)
            Q = temporal.points(pr['geo'], pp, pr['o'][sl][:, :2]); SQ = pr['S'][sl]; G, cell = temporal.breast_points(pr['geo'])
            Pm = temporal.points(res[n]['geo'], D['px'][n], res[n]['o'][g['mem']][:, :2])
            j, nfa, dS = temporal.constellation(Pm, res[n]['S'][g['mem']], Q, SQ, G, cell)
            s += f"; old: matched {j}/{len(g['mem'])} NFA_match={g3(nfa)} dS={f2(dS)} z={f2(dS*np.sqrt(len(g['mem']))/temporal.SD_S)}"
        return s

    # ---------------- (a)
    P('H8: errors of the operator on the 38 training women. runs:', os.path.relpath(runs, ROOT), ' operator:', os.path.relpath(opdir, ROOT))
    P('replay of operator.answer from the saved tables reproduces the saved region scores, LOG and DISMISSED counts for',
      sum(o for _, o in replay_ok), 'of', len(replay_ok), 'women', [w for w, o in replay_ok if not o] or '')
    P('')
    P('(a) Counts (evaluate.py). Definition quoted from evaluate.py: "Women: at least one answer region on a recent image."')
    P('    code: diagnosed = answers > 0 (answer regions with score >= region_threshold, non-empty label, on CC_recent/MLO_recent);')
    P('    woman_missed = has target and not diagnosed; woman_false = no target and diagnosed.')
    for k in ('women with a suspicious region left undiagnosed', 'women without one diagnosed', 'target regions not found',
              'answer regions that found none'):
        P(f'{k}: {summ[k]}')
        csv.append(f'count,,,{k},{summ[k]}')
    P(f"(target regions: {summ['target regions']}, women: {summ['women']})")
    P('')
    P('Per woman (recent images). maxfinal_ans = highest final score of its answer regions; maxfinal_all = highest final score of')
    P('all its candidates after the time rules (groups and new bodies, also below 0); maxfinal_hit = highest final score among the')
    P('answer regions that found a target (= margin above the threshold 0).')
    P(f"{'woman':6s} {'targets':>7s} {'found':>5s} {'answers':>7s} {'false':>5s} {'maxfinal_ans':>12s} {'maxfinal_all':>12s} {'maxfinal_hit':>12s}")
    for r in rows:
        w = r['woman']; D = W[w]; fa = []; hit = []
        for n in RECENT:
            for an in r['detail'].get(n, []):
                fa.append(an['score'])
                if an['hit']: hit.append(an['score'])
        allf = [g['final'] for n in D['cand'] for g in D['cand'][n]]+[g['final'] for n in D['out'] for g in D['out'][n]]
        found = r['targets']-r['missed']
        mfa = max(fa) if fa else None; mall = max(allf) if allf else None; mh = max(hit) if hit else None
        P(f"{w:6s} {r['targets']:7d} {found:5d} {r['answers']:7d} {r['false']:5d} {f2(mfa):>12s} {f2(mall):>12s} {f2(mh) if r['has'] else '':>12s}")
        csv.append(f"woman,{w},,targets,{r['targets']}"); csv.append(f"woman,{w},,targets_found,{found}")
        csv.append(f"woman,{w},,answer_regions,{r['answers']}"); csv.append(f"woman,{w},,false_regions,{r['false']}")
        csv.append(f"woman,{w},,maxfinal_answer,{f2(mfa, 4)}"); csv.append(f"woman,{w},,maxfinal_all_candidates,{f2(mall, 4)}")
        csv.append(f"woman,{w},,maxfinal_hit,{f2(mh, 4) if r['has'] else ''}")
    P('')

    # ---------------- (b)
    P('(b) Target regions not found')
    missed = []
    for r in rows:
        w = r['woman']
        for n in RECENT:
            I = W[w]['imgs'].get(n)
            if I is None: continue
            hits = {an['hit'] for an in I['ans'] if an['hit']}
            for t in range(1, I['nt']+1):
                if t not in hits: missed.append((w, n, t))
    P('number:', len(missed), ' ', ', '.join(f'{w} {n} #{t}' for w, n, t in missed))
    found_all = {}
    for r in rows:
        for n in RECENT:
            I = W[r['woman']]['imgs'].get(n)
            if I is None: continue
            found_all[(r['woman'], n)] = (I['nt'], len({an['hit'] for an in I['ans'] if an['hit']}))
    for w, n, t in missed:
        D = W[w]; I = D['imgs'][n]; px = D['px'][n]; z = D['z'][n]; geo = z['geo']; tag = f'missed,{w},{n}'
        m = I['tl'] == t; ys, xs = np.nonzero(m); area = len(ys)*px*px
        P(f'--- {w} {n} target #{t}')
        P(f'  area {area:.1f} mm2 (equivalent diameter {2*np.sqrt(area/np.pi):.1f} mm); bounding box y {ys.min()}-{ys.max()} x {xs.min()}-{xs.max()} px; centroid ({ys.mean():.0f}, {xs.mean():.0f})')
        csv.append(f'{tag},area_mm2,{area:.2f}')
        pl_, npl = ndi.label(I['mcm'], structure=np.ones((3, 3))); ids = np.unique(pl_[m]); ids = ids[ids > 0]
        if len(ids):
            ar = ndi.sum(np.ones_like(pl_), pl_, ids)*px*px; ed = 2*np.sqrt(ar/np.pi)
            P(f'  paint strokes (8-connected components of mc_mask meeting the region): {len(ids)}; area mm2 min/median/max '
              f'{ar.min():.3f}/{np.median(ar):.3f}/{ar.max():.3f}; equivalent diameter mm {ed.min():.2f}/{np.median(ed):.2f}/{ed.max():.2f}')
        else:
            P('  paint strokes meeting the region: 0')
        csv.append(f'{tag},paint_strokes,{len(ids)}')
        o, S, ib = z['o'], z['S'], z['ib']
        if len(o):
            dd = near_region(m, px, o[:, :2]); inn = dd <= 2.0
            A = z['pl']['A']
            P(f'  objects inside or within 2 mm: all {int(inn.sum())}; S>=-3: {int((inn & (S >= -3)).sum())}; S>=0: {int((inn & (S >= 0)).sum())}; '
              f'S>=ln7: {int((inn & (S >= LN7)).sum())}; with a body: {int((inn & (ib >= 0)).sum())}'
              + (f" (body areas mm2: {', '.join(f'{x:.2f}' for x in sorted(A[inn & (ib >= 0)]))})" if (inn & (ib >= 0)).any() else ''))
            P(f"  scores of these objects (descending): {', '.join(f'{x:.1f}' for x in sorted(S[inn], reverse=True)[:15])}{' ...' if inn.sum() > 15 else ''}")
            P(f"  of these, dskin >= {op.D_ZONE:.0f} mm (enter the group tests if S >= -3): {int((inn & (S >= op.S_GROUP) & (o[:, C['dskin']] >= op.D_ZONE)).sum())}")
            csv.append(f'{tag},objects_S_ge_-3,{int((inn & (S >= -3)).sum())}'); csv.append(f'{tag},objects_S_ge_0,{int((inn & (S >= 0)).sum())}')
            csv.append(f'{tag},objects_S_ge_ln7,{int((inn & (S >= LN7)).sum())}'); csv.append(f'{tag},objects_with_body,{int((inn & (ib >= 0)).sum())}')
        regs = z['regions']
        gd = near_region(m, px, [[g['cy'], g['cx']] for g in regs]) if regs else np.zeros(0)
        ng = 0
        for gi, g in enumerate(regs):
            if gd[gi] > 2.0: continue
            ng += 1; fz = D['fate'][(n, gi)]
            P(f"  single-image group at ({g['cy']:.0f}, {g['cx']:.0f}) px, {gd[gi]:.1f} mm from the region: {group_line(w, n, g)}")
            s = f"    fate: {fz['rule']}"
            if fz['rule'] == 'registered: unchanged':
                t = fz['t']; s += (f" (k={t['k']} nu={t['nu']} P_A={g3(t['pa'])} P_B={g3(t['pb'])} P_e={g3(t['pe'])} n_old={t['n_old']} "
                                   f"n_new={t['n_new']} n_gone={t['n_gone']} pi={f2(t['pi'])} P_c={g3(t['pc'])})")
            if 'single' in fz:
                s += f"; single-image final = score - log10 4 = {f2(fz['single'])}"
                if fz['sel']: s += f"; selected pair with {fz['sel'][2]} group score {f2(fz['sel'][3]['score'])}: pair final {f2(fz['sel'][0])} (f={f2(fz['sel'][1], 3)})"
                elif fz['best_pair']: s += f"; best pair (not selected, one-to-one) {f2(fz['best_pair'][0])}"
                else: s += '; no partner within TOL_V'
                s += f"; final {f2(fz['final'])}"
                if 't' in fz: t = fz['t']; s += f" [registered test: P_e={g3(t['pe'])} P_c={g3(t['pc'])} nu={t['nu']}]"
            P(s)
            if fz['rule'] in ('stable', 'old'): P('    numbers: '+time_text(w, n, g))
            inf = [e for e in D['z']['INFO'].get(n, []) if e[0] == g['cy'] and e[1] == g['cx']]
            if inf: P(f"    INFO (answer without time rule): final {f2(inf[0][2])}, members as calcifications {inf[0][7]}")
            csv.append(f"{tag},group_{gi}_score,{g['score']:.4f}"); csv.append(f"{tag},group_{gi}_fate,{fz['rule']}")
        if ng == 0: P('  single-image groups with centroid inside or within 2 mm: none')
        csv.append(f'{tag},groups_near,{ng}')
        if I['ans']:
            dl = [(dist_to_set(ys, xs, an['cy'], an['cx'])*px, an) for an in I['ans']]; dmin, an = min(dl, key=lambda t: t[0])
            P(f"  nearest answer region of the image: centroid ({an['cy']:.0f}, {an['cx']:.0f}), final {f2(an['score'])}, {dmin:.1f} mm from the region"
              + (f" (it found target #{an['hit']})" if an['hit'] else ''))
            csv.append(f'{tag},nearest_answer_mm,{dmin:.2f}')
        else:
            P('  nearest answer region of the image: none (no answer region in this image)')
        lg = D['LOG'].get(n)
        P(f"  registration NFA of the image: {g3(lg['reg'][0]) if lg and lg['reg'] else ('none (no landmarks)' if lg else 'no prior')}"
          f" (m={lg['reg'][1] if lg and lg['reg'] else '-'}); EPS_GROUP={temporal.EPS_GROUP}, EPS_NEW={temporal.EPS_NEW}")
        dg = grid_d(geo, px, ys, xs); fd = rect_d(I['fld'], ys, xs)*px
        P(f"  distance to the breast edge (coarse grid geo['d']): min over the region {float(dg.min()):.1f} mm, at the centroid "
          f"{float(grid_d(geo, px, np.array([ys.mean()]), np.array([xs.mean()]))[0]):.1f} mm; to the field border: min {float(fd.min()):.1f} mm, at the centroid "
          f"{float(rect_d(I['fld'], ys.mean(), xs.mean())*px):.1f} mm")
        on = 'MLO_recent' if n == 'CC_recent' else 'CC_recent'
        if (w, on) in found_all:
            a_, b_ = found_all[(w, on)]
            P(f"  other view ({on}): {a_} target region(s), {b_} found" + ('' if a_ else ' (no target region drawn in the other view)'))
            csv.append(f'{tag},other_view_targets,{a_}'); csv.append(f'{tag},other_view_found,{b_}')
    P('')

    # ---------------- (c)
    P('(c) Answer regions that found no target')
    nf = 0
    for r in rows:
        w = r['woman']; D = W[w]
        for n in RECENT:
            I = D['imgs'].get(n)
            if I is None: continue
            px = D['px'][n]; z = D['z'][n]; o = z['o']
            for an in I['ans']:
                if an['hit']: continue
                nf += 1; g = D['out'][n][an['k']-1]; rule = rule_of(w, n, g); tag = f'false,{w},{n}'
                P(f"--- #{nf} {w} {n} answer region {an['k']}: centroid ({an['cy']:.0f}, {an['cx']:.0f}) px, final {f2(an['score'])}, rule: {rule}")
                csv.append(f"{tag},centroid_y,{an['cy']:.1f}"); csv.append(f"{tag},centroid_x,{an['cx']:.1f}")
                csv.append(f"{tag},final,{an['score']:.4f}"); csv.append(f'{tag},rule,{rule}')
                if rule == 'new body':
                    ent = [e for e in D['LOG'][n]['new'] if e[0] == g['cy'] and e[1] == g['cx']][0]
                    ntb = op.E_NEW/2/(temporal.Q_NEW*10**ent[3])
                    P(f"  new body: area {ent[2]:.2f} mm2, object score S={f2(g['s'])}, score -log10(nt Q_NEW/(E_NEW/2)) = {f2(ent[3])} -> nt = {ntb:.2f}; "
                      f"registration NFA {g3(D['LOG'][n]['reg'][0])} (m={D['LOG'][n]['reg'][1]})")
                    csv.append(f'{tag},nt,{ntb:.0f}')
                else:
                    single = g['score']-math.log10(len(D['names'])/op.E_SINGLE); s = D['sel'].get(id(g))
                    P(f"  {group_line(w, n, g)} mu={g3(g['mu'])}; single-image final {f2(single)}"
                      + (f"; pair with {s[2]} group ({s[3]['cy']:.0f}, {s[3]['cx']:.0f}) score {f2(s[3]['score'])} k={s[3]['k']}: pair final {f2(s[0])}, f={f2(s[1], 3)}, nipple distances {f2(s[4], 1)} / {f2(s[5], 1)} mm" if s else '; no selected pair'))
                    P('  time: '+time_text(w, n, g))
                    csv.append(f"{tag},k,{g['k']}"); csv.append(f"{tag},score,{g['score']:.4f}"); csv.append(f'{tag},single_final,{single:.4f}')
                    if s: csv.append(f'{tag},pair_final,{s[0]:.4f}'); csv.append(f'{tag},pair_f,{s[1]:.4f}')
                mem = np.asarray(g['mem'], int); M = o[mem][:, :2]
                if I['ptree'] is not None:
                    dpa, _ = I['ptree'].query(M); npaint = int((dpa <= 6).sum())
                else:
                    npaint = 0
                dsk = o[mem, C['dskin']]; dfb = rect_d(I['fld'], M[:, 0], M[:, 1])*px
                _, side = temporal.nipple(z['geo']['d'] > 0, z['geo']['q']); r0, r1, c0, c1 = I['fld']
                dchest = ((an['cx']-c0) if side == 1 else (c1-1-an['cx']))*px
                P(f"  members {len(mem)}, within 6 px of paint {npaint}{'' if I['ptree'] is not None else ' (no paint in the image)'}; mean distance of members to the breast edge {dsk.mean():.1f} mm, "
                  f"to the field border {dfb.mean():.1f} mm; centroid to the chest-side border {dchest:.1f} mm")
                ht = r['has']
                if I['nt']:
                    P(f"  woman has targets: yes; nearest target region of this image at {an['dist_mm']:.1f} mm"
                      + (f" (target #{an['target']}, found by answer region {[b['k'] for b in I['ans'] if b['hit'] == an['target']]} of higher or equal score)"
                         if an['dist_mm'] <= 2.0 else ''))
                else:
                    P(f"  woman has targets: {'yes (other view only)' if ht else 'no'}; no target region in this image")
                csv.append(f'{tag},members,{len(mem)}'); csv.append(f'{tag},members_at_paint,{npaint}')
                csv.append(f'{tag},mean_dskin_mm,{dsk.mean():.2f}'); csv.append(f'{tag},mean_dfield_mm,{dfb.mean():.2f}')
                csv.append(f'{tag},dchest_mm,{dchest:.2f}'); csv.append(f'{tag},woman_has_targets,{ht}')
                csv.append(f"{tag},dist_target_mm,{an['dist_mm']:.2f}" if I['nt'] else f'{tag},dist_target_mm,')
    P('')

    # ---------------- (d)
    P('(d) Calcification answers (rows of mc with score >= mc_threshold)')
    for k in ('recent', 'prior'):
        v = np.array(mc_stats[k]); P(f'  {k} images: {len(v)}; mean count per image {v.mean():.2f} (median {np.median(v):.0f}, max {v.max()})')
    v = np.array(mc_stats['recent']+mc_stats['prior']); P(f'  all images: {len(v)}; mean count per image {v.mean():.2f}')
    P(f'  within 6 px of paint (images with paint): {mc_near[0]} of {mc_near[1]-sum(c for _, _, c in mc_nopaint)}; '
      f'share over all answers {mc_near[0]}/{mc_near[1]} = {mc_near[0]/max(mc_near[1], 1):.3f}')
    P(f'  images without any paint: {len(mc_nopaint)}; calcification answers in them: {sum(c for _, _, c in mc_nopaint)} '
      f'(mean {np.mean([c for _, _, c in mc_nopaint]) if mc_nopaint else 0:.2f} per image)')
    csv.append(f'mc,,,mean_per_image_all,{v.mean():.3f}'); csv.append(f'mc,,,within_6px_paint,{mc_near[0]}')
    csv.append(f'mc,,,total,{mc_near[1]}'); csv.append(f'mc,,,images_without_paint,{len(mc_nopaint)}')
    csv.append(f'mc,,,answers_in_images_without_paint,{sum(c for _, _, c in mc_nopaint)}')
    P('')

    # ---------------- (e)
    tm = np.array(tm); rss = np.array(rss)
    P('(e) Time and memory per woman (internals time, maxrss_mb). Measured with 6 women running concurrently on this machine, single thread each.')
    P(f'  time: median {np.median(tm):.0f} s ({np.median(tm)/60:.1f} min), max {tm.max():.0f} s ({tm.max()/60:.1f} min), woman {women[int(np.argmax(tm))]}; limit 30 min')
    P(f'  peak memory: median {np.median(rss):.0f} MB, max {rss.max():.0f} MB, woman {women[int(np.argmax(rss))]}; limit 4 GB')
    csv.append(f'time,,,median_s,{np.median(tm):.1f}'); csv.append(f'time,{women[int(np.argmax(tm))]},,max_s,{tm.max():.1f}')
    csv.append(f'memory,,,median_mb,{np.median(rss):.1f}'); csv.append(f'memory,{women[int(np.argmax(rss))]},,max_mb,{rss.max():.1f}')
    P('')

    # ---------------- (f)
    P('(f) Target regions found')
    cnt = {}; npair_single = 0
    for r in rows:
        w = r['woman']; D = W[w]
        for n in RECENT:
            I = D['imgs'].get(n)
            if I is None: continue
            for an in sorted(I['ans'], key=lambda a: a['hit']):
                if not an['hit']: continue
                g = D['out'][n][an['k']-1]; rule = rule_of(w, n, g); cnt[rule] = cnt.get(rule, 0)+1
                single = g['score']-math.log10(len(D['names'])/op.E_SINGLE) if rule != 'new body' else None
                if rule == 'pair' and single >= op.REGION_THRESHOLD: npair_single += 1
                s = D['sel'].get(id(g))
                P(f"  {w} {n} target #{an['hit']}: {rule}, final {f2(an['score'])}, k={g['k']}, single-image final {f2(single)}"
                  + (f", pair final {f2(s[0])}" if s else ''))
                csv.append(f"found,{w},{n},target_{an['hit']}_rule,{rule}"); csv.append(f"found,{w},{n},target_{an['hit']}_final,{an['score']:.4f}")
                csv.append(f"found,{w},{n},target_{an['hit']}_k,{g['k']}")
    for k, v in sorted(cnt.items()): P(f'  by rule: {k}: {v}'); csv.append(f'found,,,by_rule_{k},{v}')
    P(f'  (rule = the term that gives the final score: "pair" when the selected pair score exceeds score - log10 4 and is >= 0;')
    P(f'   of the "pair" ones, single-image final >= 0 as well: {npair_single})')
    csv.append(f'found,,,pair_with_single_also_ge_0,{npair_single}')
    P('  single-image groups with centroid inside a target region or within 2 mm that a time rule dismissed:')
    nd = 0
    for r in rows:
        w = r['woman']; D = W[w]
        for n in RECENT:
            I = D['imgs'].get(n)
            if I is None or not I['nt']: continue
            regs = D['z'][n]['regions']
            for gi, g in enumerate(regs):
                fz = D['fate'][(n, gi)]
                if fz['rule'] not in ('stable', 'old', 'registered: unchanged'): continue
                dd = near_region(I['tl'] > 0, D['px'][n], [[g['cy'], g['cx']]])[0]
                if dd > 2.0: continue
                nd += 1; ti = I['tl'][int(round(g['cy'])), int(round(g['cx']))]
                hit = ti in {an['hit'] for an in I['ans']}
                P(f"    {w} {n} group ({g['cy']:.0f}, {g['cx']:.0f}) {group_line(w, n, g)}: {fz['rule']}, {dd:.1f} mm from a target; that target found by another region: {hit if ti else 'n/a (outside)'}"
                  + (f" (P_e={g3(fz['t']['pe'])} P_c={g3(fz['t']['pc'])} nu={fz['t']['nu']})" if 't' in fz and fz['rule'].startswith('reg') else ''))
                csv.append(f"dismissed_in_target,{w},{n},group_{gi},{fz['rule']}")
    if nd == 0: P('    none')
    open(otxt, 'w').write('\n'.join(L)+'\n')
    open(ocsv, 'w').write('\n'.join(csv)+'\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
