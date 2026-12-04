# Derived from reviews/P1_map_s3_value.py by referee P (copied unchanged except: output dir /lab/work/r2/layout/out -> work/r2/layout/out).
"""Stage 3: value of the layout model against the operator's (round_1) errors.
(a) missed targets vs map; unboxed projected sites per frame
(b) operator false answers near a projected (unboxed) map site
(c) leave-one-frame-out map oracle: the per-frame alignment uses ONLY the operator's answer points.
Outputs: /lab/work/r2/layout/out/value.txt, false_answers_vs_map.csv, lofo_frames.csv"""
import numpy as np, pickle, collections, csv
from P1_map_lib import load_frames, apply, inv, match, ransac_sim, SESS
OUT = '/lab/work/r2/layout/out'
F = load_frames()
M = pickle.load(open(f'{OUT}/maps.pkl', 'rb'))
W_, H_ = 640, 512
lines = []


def inside(p, margin=0.0):
    return (p.real >= -0.5 + margin) & (p.real <= W_ - 0.5 - margin) & (p.imag >= -0.5 + margin) & (p.imag <= H_ - 0.5 - margin)


def errors(k, pts):
    f = F[k]
    if len(pts) == 0:
        pts = np.zeros((0, 3))
    p, found, used = match(f['boxes'], np.asarray(pts, float), -np.inf)
    ap = ~f['at']
    return np.array([((found < 0) & ap).sum(), ((found < 0) & f['at']).sum(), (~used).sum()]), found, used, p


def op_answer(k):
    f = F[k]
    return f['mines'][f['mines'][:, 2] >= f['thr']]


def as_pts(P):
    return np.stack([P.imag, P.real, np.ones(len(P))], 1) if len(P) else np.zeros((0, 3))


# per-site observation positions (map coords) for LOFO
obs = {s: collections.defaultdict(list) for s in SESS}
for s in SESS:
    m = M[s]
    for k, a in m['assign'].items():
        p = apply(m['G'][k], F[k]['z'])
        for bi in np.where(a >= 0)[0]:
            obs[s][a[bi]].append((k, p[bi]))

# ---------- (a) and (b): truth transforms (built from targets)
miss_total = collections.Counter(); miss_reg = collections.Counter(); miss_site = collections.Counter()
unboxed_in_frame = 0; unboxed_in_frame_m = 0; frames_reg = 0
fa_rows = []; fa_total = 0; fa_reg = 0; fa_near = 0; fa_near_unboxed = 0
for k in sorted(F):
    f = F[k]; s = f['sess']; m = M[s]
    pts = op_answer(k)
    e, found, used, p = errors(k, pts)
    missed = np.where(found < 0)[0]
    for bi in missed:
        miss_total['AT' if f['at'][bi] else 'AP'] += 1
    fa_total += (~used).sum()
    if k not in m['G']:
        continue
    frames_reg += 1
    a = m['assign'][k]
    for bi in missed:
        miss_reg['AT' if f['at'][bi] else 'AP'] += 1
        if a[bi] >= 0:
            miss_site['AT' if f['at'][bi] else 'AP'] += 1
    P = apply(inv(m['G'][k]), m['sites'])
    boxed = set(a[a >= 0].tolist())
    inb = [si for si in range(len(P)) if inside(P[si]) and si not in boxed]
    unboxed_in_frame += len(inb)
    unboxed_in_frame_m += sum(1 for si in inb if inside(P[si], 0.5 * f['medAT']))
    for j in np.where(~used)[0]:
        fa_reg += 1
        z = p[j, 1] + 1j * p[j, 0]
        d = np.abs(P - z); si = int(np.argmin(d)); near = d[si] <= 0.5 * f['medAT']
        fa_near += near; fa_near_unboxed += near and si not in boxed
        fa_rows.append(dict(frame=k, sess=s, y=p[j, 0], x=p[j, 1], score=round(p[j, 2], 3), nearest_site=si,
                            dist_AT=round(d[si] / f['medAT'], 3), within_0p5AT=int(near), site_boxed_in_frame=int(si in boxed)))
with open(f'{OUT}/false_answers_vs_map.csv', 'w') as fh:
    w = csv.DictWriter(fh, list(fa_rows[0].keys())); w.writeheader(); [w.writerow(r) for r in fa_rows]
lines.append('(a) operator misses: total ' + str(dict(miss_total)) + f'; in registered frames ({frames_reg}) ' + str(dict(miss_reg)) +
             '; of these assigned to a map site ' + str(dict(miss_site)) + ' (by construction every box is a site; singletons included)')
lines.append(f'    map sites projected inside registered frames but with no box: {unboxed_in_frame} (centre in frame), '
             f'{unboxed_in_frame_m} (>=0.5 AT inside the border)')
lines.append(f'(b) operator false answers: total {fa_total}; in registered frames {fa_reg}; within 0.5 AT of a projected map site {fa_near} '
             f'(of which site unboxed in that frame: {fa_near_unboxed})')

# ---------- (c) LOFO oracle
def lofo_sites(s, k, minobs=1):
    ids, pos = [], []
    for si, v in obs[s].items():
        q = [p for kk, p in v if kk != k]
        if len(q) >= minobs:
            ids.append(si); pos.append(np.mean(q))
    return np.array(ids), np.array(pos)


def lofo_rows(minobs):
  rows = []
  for k in sorted(F):
    f = F[k]; s = f['sess']; m = M[s]
    pts = op_answer(k)
    ids, S = lofo_sites(s, k, minobs)
    A = pts[:, 1] + 1j * pts[:, 0] if len(pts) else np.zeros(0, complex)
    r = ransac_sim(A, S, 0.35, 1 / 60, 1 / 6, min_pair=3.0) if len(A) >= 2 else dict(T=None, n=0, second=0)
    row = dict(frame=k, sess=s, n_ans=len(A), inl=r['n'], second=r['second'], truth_reg=int(k in m['G']))
    est_P = None
    if r['T'] is not None:
        Tm2f = inv(r['T'])  # map -> frame
        est_P = apply(Tm2f, S)
        row['est_scale'] = 1 / abs(r['T'][0])
        if k in m['G']:
            tru_P = apply(inv(m['G'][k]), S)
            sel = inside(tru_P)
            dd = np.abs(est_P - tru_P)[sel] if sel.any() else np.abs(est_P - tru_P)
            row['err_AT'] = float(np.median(dd) / f['medAT'])
            row['wrong'] = int(row['err_AT'] > 0.35)
    row['true_scale'] = 1 / abs(m['G'][k][0]) if k in m['G'] else np.nan
    row['medAT'] = f['medAT']
    rows.append((row, est_P, ids))
  return rows


ROWS = {1: lofo_rows(1), 3: lofo_rows(3)}
rows = ROWS[1]

SR = pickle.load(open(f'{OUT}/stats.pkl', 'rb'))['site_rows']
MAJ = {(r['sess'], r['site']): r['majority'][:2] for r in SR}
variants = {}
def run_variant(name, minin, margin_req, mode, rows=ROWS[1]):
    tot = {s: np.zeros(3, int) for s in SESS}; nsucc = collections.Counter(); nwrong = collections.Counter(); nunk = collections.Counter()
    for row, est_P, ids in rows:
        k = row['frame']; s = row['sess']; f = F[k]
        ok = est_P is not None and row['inl'] >= minin and row['inl'] - row['second'] >= margin_req
        if mode == 'operator':
            ok = False
        if mode == 'truthT':
            m = M[s]
            ok = k in m['G']
            if ok:
                est_P = apply(inv(m['G'][k]), m['sites']); ids = np.arange(len(m['sites']))
        if ok:
            nsucc[s] += 1
            if mode == 'truthT':
                pass
            elif 'wrong' in row:
                nwrong[s] += row['wrong']
            else:
                nunk[s] += 1
            sel = inside(est_P)
            if mode == 'unionAT':
                sel &= np.array([MAJ[(s, int(i))] == 'at' for i in ids], bool)
            P = est_P[sel]
            ans = as_pts(P)
            if mode in ('union', 'unionAT'):
                op = op_answer(k)
                if len(op):
                    zo = op[:, 1] + 1j * op[:, 0]
                    far = np.array([np.abs(P - z).min() > 0.5 * f['medAT'] if len(P) else True for z in zo])
                    extra = op[far].copy(); extra[:, 2] = 0.5
                    ans = np.concatenate([ans, extra]) if len(extra) else ans
            e = errors(k, ans)[0]
        else:
            e = errors(k, op_answer(k))[0]
        tot[s] += e
    allt = sum(tot.values())
    variants[name] = (tot, allt, nsucc, nwrong, nunk)


run_variant('operator (round_1)', 0, 0, 'operator')
for minin in (3, 4):
    for mr in (0, 1):
        run_variant(f'LOFO map, >={minin} inliers, margin>={mr}', minin, mr, 'replace')
run_variant('LOFO map >=4 inl, union with operator pts', 4, 0, 'union')
run_variant('LOFO map >=4 inl, AT-class sites only + operator pts elsewhere', 4, 0, 'unionAT')
run_variant('LOFO map (sites seen in >=3 other frames), >=4 inl', 4, 0, 'replace', ROWS[3])
run_variant('LOFO map (sites >=3 frames), >=4 inl, AT-class sites only + operator pts elsewhere', 4, 0, 'unionAT', ROWS[3])
run_variant('TRUE transform (from boxes) + full map [not legitimate; ceiling]', 0, 0, 'truthT')

lines.append('\n(c) LOFO oracle (map from other frames, uses targets; per-frame alignment uses ONLY operator answer points). '
             'Errors over all 217 frames [AP missed, AT missed, false answers]; frames where alignment not accepted use the operator answer.')
lines.append('| variant | AP missed | AT missed | false | frames aligned (M/N/A) | of which wrong vs truth (M/N/A) | aligned but truth unknown |')
lines.append('|---|---|---|---|---|---|---|')
for name, (tot, allt, ns, nw, nu) in variants.items():
    lines.append(f'| {name} | {allt[0]} | {allt[1]} | {allt[2]} | {ns["morning"]}/{ns["noon"]}/{ns["afternoon"]} | '
                 f'{nw["morning"]}/{nw["noon"]}/{nw["afternoon"]} | {sum(nu.values())} |')
lines.append('\nPer-session [AP missed, AT missed, false]:')
lines.append('| variant | morning | noon | afternoon |'); lines.append('|---|---|---|---|')
for name, (tot, allt, ns, nw, nu) in variants.items():
    lines.append(f'| {name} | {tot["morning"].tolist()} | {tot["noon"].tolist()} | {tot["afternoon"].tolist()} |')
# alignment diagnostics
R0 = [r for r, _, _ in rows]
for minin in (3, 4):
    acc = [r for r in R0 if r['inl'] >= minin]
    wr = [r for r in acc if r.get('wrong') == 1]
    lines.append(f'alignment >= {minin} inliers: accepted {len(acc)} frames; with truth available {sum("wrong" in r for r in acc)}; wrong {len(wr)}; '
                 f'frames with <{minin} answer points: {sum(r["n_ans"] < minin for r in R0)}')
with open(f'{OUT}/lofo_frames.csv', 'w') as fh:
    keys = ['frame', 'sess', 'n_ans', 'inl', 'second', 'truth_reg', 'est_scale', 'true_scale', 'medAT', 'err_AT', 'wrong']
    w = csv.DictWriter(fh, keys); w.writeheader()
    for r in R0:
        w.writerow({kk: (round(r[kk], 3) if isinstance(r.get(kk), float) else r.get(kk, '')) for kk in keys})
open(f'{OUT}/value.txt', 'w').write('\n'.join(lines))
print('\n'.join(lines))
