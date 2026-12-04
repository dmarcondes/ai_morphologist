"""P2_thermal_analyse.py -> /tmp/p2/thermal/tables.md (+ per-box csv). Reads /tmp/p2/thermal/{check,A,B}."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P2_thermal_common as C, P2_thermal_run as RUN
import numpy as np
from scipy import ndimage as ndi
ORG = C.ROOT + '/organiser_runs/round_2/outputs'
OUT = []
def pr(*a): s = ' '.join(str(x) for x in a); print(s); OUT.append(s)
def ans(M, thr): return M[M[:, 2] >= thr]
def org(fid):
    o = np.load(f'{ORG}/{fid}.npz'); return o['mines'], float(o['threshold'])
SESS = ['morning', 'noon', 'afternoon']
def sbin(S): return '<12' if S < 12 else '12-20' if S < 20 else '20-30' if S < 30 else '>=30'
SB = ['<12', '12-20', '20-30', '>=30']
def zbin(z): return '<1' if z < 1 else '1-2' if z < 2 else '2-4' if z < 4 else '4-8' if z < 8 else '>=8'
ZB = ['<1', '1-2', '2-4', '4-8', '>=8']

# ---------------------------------------------------------------- check
pr('## Check: unmodified operator vs organiser outputs (10 frames)\n')
pr('| frame | answers here | answers organiser | identical | max |diff| (all rows) | s |'); pr('|---|---|---|---|---|---|')
for fid in RUN.CHECK_FIDS:
    p = f'{C.OUT}/check/{fid}.npz'
    if not os.path.exists(p): pr(f'| {fid} | missing |'); continue
    o = np.load(p); a = ans(o['mines'], float(o['threshold'])); M0, t0 = org(fid); b = ans(M0, t0)
    same = a.shape == b.shape and np.array_equal(a, b)
    d = np.abs(o['mines'] - M0).max() if o['mines'].shape == M0.shape else 'shape differs'
    pr(f'| {fid} | {len(a)} | {len(b)} | {same} | {d} | {float(o["sec"]):.1f} |')

# ---------------------------------------------------------------- Test A
def ring_mask(b, others, H=512, W=640, k0=1.5, k1=2.5):
    cy, cx = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; h, w = b[2] - b[0] + 1, b[3] - b[1] + 1
    yy, xx = np.mgrid[0:H, 0:W]; dy, dx = np.abs(yy - cy), np.abs(xx - cx)
    m = (dy <= k1 * h / 2) & (dx <= k1 * w / 2) & ~((dy <= k0 * h / 2) & (dx <= k0 * w / 2))
    for o in others: m[max(o[0] - 2, 0):o[2] + 3, max(o[1] - 2, 0):o[3] + 3] = False
    return m

def box_z(tau, boxes):
    Z = []
    for j, b in enumerate(boxes):
        h, w = b[2] - b[0] + 1, b[3] - b[1] + 1
        mu = tau[b[0]:b[2] + 1, b[1]:b[3] + 1].mean()
        rm = ring_mask(b, [o for i, o in enumerate(boxes) if i != j])
        if rm.sum() < 10: rm = ring_mask(b, [])
        med = np.median(tau[rm])
        U = ndi.uniform_filter(tau, size=(h, w), mode='nearest')
        ok = np.zeros(tau.shape, bool); ok[h // 2 + 1:512 - h // 2 - 1:4, w // 2 + 1:640 - w // 2 - 1:4] = True
        for o in boxes: ok[max(o[0] - h // 2 - 1, 0):o[2] + h // 2 + 2, max(o[1] - w // 2 - 1, 0):o[3] + w // 2 + 2] = False
        v = U[ok]; sd = 1.4826 * np.median(np.abs(v - np.median(v)))
        Z.append(abs(mu - med) / sd)
    return np.array(Z)

rows = []; fa = {}; failedA = []
for fid in C.fids():
    p = f'{C.OUT}/A/{fid}.npz'
    if not os.path.exists(p): continue
    o = np.load(p)
    if 'failed' in o.files: failedA.append((fid, str(o['failed']))); continue
    rgb, lw, boxes, cls, m = C.load(fid)
    aA = ans(o['mines'], float(o['threshold'])); M0, t0 = org(fid); a0 = ans(M0, t0)
    tA, pA = C.match(boxes, aA); t0f, p0 = C.match(boxes, a0)
    fa[fid] = ((pA < 0).sum(), (p0 < 0).sum(), len(aA), len(a0))
    tau = C.model().thermal_scalar(lw); Z = box_z(tau, boxes)
    for j, b in enumerate(boxes):
        S = np.sqrt((b[2] - b[0] + 1.0) * (b[3] - b[1] + 1.0))
        rows.append(dict(fid=fid, j=j, sess=C.session(fid), grp=cls[j][:2].upper(), S=S, sb=sbin(S), z=Z[j], zb=zbin(Z[j]),
                         fA=int(tA[j] >= 0), f0=int(t0f[j] >= 0), scA=aA[tA[j], 2] if tA[j] >= 0 else np.nan))
import csv
with open(f'{C.OUT}/A_boxes.csv', 'w') as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); [w.writerow(r) for r in rows]
nfr = len(fa)
pr(f'\n## Test A: every box covered in the visible image only ({nfr} frames, {len(rows)} boxes)\n')
if failedA: pr('Cover failed:', failedA)
def cell(sel, key):
    if not sel: return '-'
    k = sum(r[key] for r in sel); return f'{k / len(sel):.2f} ({k}/{len(sel)})'
for grp in ('AP', 'AT'):
    pr(f'\n### {grp}: recall Test A | unmodified (organiser run)\n')
    pr('| session | ' + ' | '.join(SB) + ' | all |'); pr('|---' * 6 + '|')
    for s in SESS + ['all']:
        line = []
        for b in SB + ['all']:
            sel = [r for r in rows if r['grp'] == grp and (s == 'all' or r['sess'] == s) and (b == 'all' or r['sb'] == b)]
            line.append(f'{cell(sel, "fA")} \\| {cell(sel, "f0")}' if sel else '-')
        pr(f'| {s} | ' + ' | '.join(line) + ' |')
pr('\n### Answers on no box (false answers)\n')
pr('| session | frames | FA Test A | FA/frame A | FA unmodified | FA/frame unmod | answers A | answers unmod | frames with 0 answers A |'); pr('|---' * 9 + '|')
for s in SESS + ['all']:
    F = [f for f in fa if s == 'all' or C.session(f) == s]
    a = sum(fa[f][0] for f in F); b = sum(fa[f][1] for f in F)
    pr(f'| {s} | {len(F)} | {a} | {a / len(F):.2f} | {b} | {b / len(F):.2f} | {sum(fa[f][2] for f in F)} | {sum(fa[f][3] for f in F)} | {sum(fa[f][2] == 0 for f in F)} |')
FAv = np.array([fa[f][0] for f in fa]); pr(f'\nFA per frame, Test A: distribution {np.bincount(FAv).tolist()} (index = FA count)')
pr('\n### Scores of the boxes found in Test A\n')
pr('| group | session | [0,1) | [1,3) | >=3 |'); pr('|---|---|---|---|---|')
for grp in ('AP', 'AT', 'all'):
    for s in SESS + ['all']:
        sc = np.array([r['scA'] for r in rows if r['fA'] and (grp == 'all' or r['grp'] == grp) and (s == 'all' or r['sess'] == s)])
        if len(sc) == 0 and s != 'all': continue
        pr(f'| {grp} | {s} | {(sc < 1).sum()} | {((sc >= 1) & (sc < 3)).sum()} | {(sc >= 3).sum()} |')
pr('\n### Test A recall by thermal contrast z of the box (tau = thermal_scalar, original lwir)\n')
pr('| group | session | ' + ' | '.join(ZB) + ' | all |'); pr('|---' * 8 + '|')
for grp in ('AP', 'AT', 'all'):
    for s in SESS + ['all']:
        line = []
        for b in ZB + ['all']:
            sel = [r for r in rows if (grp == 'all' or r['grp'] == grp) and (s == 'all' or r['sess'] == s) and (b == 'all' or r['zb'] == b)]
            line.append(cell(sel, 'fA'))
        pr(f'| {grp} | {s} | ' + ' | '.join(line) + ' |')
pr('\nSame bins, unmodified operator (for reference):\n')
pr('| group | ' + ' | '.join(ZB) + ' |'); pr('|---' * 6 + '|')
for grp in ('AP', 'AT', 'all'):
    pr(f'| {grp} | ' + ' | '.join(cell([r for r in rows if (grp == 'all' or r['grp'] == grp) and r['zb'] == b], 'f0') for b in ZB) + ' |')
zs = np.array([r['z'] for r in rows]); pr(f'\nz quantiles (all boxes) 10/25/50/75/90 %: {np.round(np.percentile(zs, [10, 25, 50, 75, 90]), 2).tolist()}')

# independent second count of the Test A headline (Euclidean 2 px, own code)
def count2(boxes, pts):
    used = set(); got = set()
    for i in sorted(range(len(pts)), key=lambda i: -pts[i, 2]):
        for j in range(len(boxes)):
            if j in got: continue
            y0, x0, y1, x1 = boxes[j]; y, x = pts[i, 0], pts[i, 1]
            d = np.hypot(max(y0 - y, 0, y - y1), max(x0 - x, 0, x - x1))
            if d <= 2: got.add(j); used.add(i); break
    return len(got), len(pts) - len(used)
g2 = {'AP': [0, 0], 'AT': [0, 0]}; fa2 = 0
for fid in fa:
    o = np.load(f'{C.OUT}/A/{fid}.npz'); P = o['mines'][o['mines'][:, 2] >= float(o['threshold'])]
    t = np.load(f'{C.ROOT}/data/{fid}/frame_target.npz', allow_pickle=True); B = t['boxes']; K = np.array([str(c)[:2].upper() for c in t['classes']])
    for grp in ('AP', 'AT'):
        k, _ = count2(B[K == grp], P); g2[grp][0] += k; g2[grp][1] += (K == grp).sum()
    fa2 += count2(B, P)[1]
pr(f'\nSecond count (separate code, Euclidean 2 px, per class group matched separately): AP {g2["AP"][0]}/{g2["AP"][1]}, AT {g2["AT"][0]}/{g2["AT"][1]}, FA {fa2}')
pr(f'First count: AP {sum(r["fA"] for r in rows if r["grp"]=="AP")}/{sum(r["grp"]=="AP" for r in rows)}, AT {sum(r["fA"] for r in rows if r["grp"]=="AT")}/{sum(r["grp"]=="AT" for r in rows)}, FA {FAv.sum()}')

# ---------------------------------------------------------------- Test B
pr('\n## Test B: synthetic thermal discs on the grey (arc-length) thermal image, visible image unchanged\n')
FB = RUN.b_frames(); recs = []; base = {}; realc = []; patrecs = []; missing = 0
for fid in FB:
    pb = f'{C.OUT}/B/{fid}_base.npz'
    if not os.path.exists(pb): missing += 1; continue
    o = np.load(pb); M, thr = o['mines'], float(o['threshold']); A0 = ans(M, thr)
    rgb, lw, boxes, cls, m, g, R_AT, s = RUN.frame_params(fid)
    tb, pb_ = C.match(boxes, A0); base[fid] = dict(n=len(A0), hit=(tb >= 0).sum(), fa=(pb_ < 0).sum(), nb=len(boxes), R_AT=R_AT, s=s)
    # real boxes: c in the grey image
    for j, b in enumerate(boxes):
        S = np.sqrt((b[2] - b[0] + 1.0) * (b[3] - b[1] + 1.0)); r = max((S - 4) / 2, 1.0)
        cy, cx = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; yy, xx = np.mgrid[0:512, 0:640]
        disc = (yy - cy) ** 2 + (xx - cx) ** 2 <= r * r
        rm = ring_mask(b, [o2 for i, o2 in enumerate(boxes) if i != j]);  rm = rm if rm.sum() >= 10 else ring_mask(b, [])
        realc.append(dict(sess=C.session(fid), grp=cls[j][:2].upper(), c=(g[disc].mean() - np.median(g[rm])) / s))
    for f in sorted(os.listdir(f'{C.OUT}/B')):
        if not f.startswith(fid + '_') or 'base' in f or f.endswith('.tmp.npz'): continue
        kind, rc, c = f[:-4].split('_')[1:]; c = int(c); o = np.load(f'{C.OUT}/B/{f}')
        P, R = o['P'], float(o['R']); M2, thr2 = o['mines'], float(o['threshold']); A2 = ans(M2, thr2)
        near = np.zeros(len(A2), bool)
        for y, x in P:
            dA = np.hypot(A2[:, 0] - y, A2[:, 1] - x) if len(A2) else np.zeros(0)
            dM = np.hypot(M2[:, 0] - y, M2[:, 1] - x) if len(M2) else np.zeros(0)
            near |= dA <= R + 2
            dB = np.hypot(A0[:, 0] - y, A0[:, 1] - x) if len(A0) else np.zeros(0)
            rec = dict(fid=fid, sess=C.session(fid), kind=kind, rc=rc, c=c, ans=int((dA <= R + 2).any()),
                       best=float(M2[dM <= R + 2, 2].max()) if (dM <= R + 2).any() else np.nan, base_near=int((dB <= R + 2).any()))
            (recs if kind == 'rand' else patrecs).append(rec)
        t2, p2 = C.match(boxes, A2)
        if kind == 'rand':
            recs[-1]  # per-run record for other answers
            base[fid].setdefault('runs', {})[(rc, c)] = dict(other=int((~near).sum()), other_fa=int(((~near) & (p2 < 0)).sum()), hit=int((t2 >= 0).sum()))
pr(f'{len(base)} frames with baseline ({missing} missing). Frames per session: ' + ', '.join(f'{s} {sum(C.session(f) == s for f in base)}' for s in SESS))
pr('Baseline (grey thermal, no implants): answers %d, boxes found %d/%d, FA %d' % (sum(b['n'] for b in base.values()), sum(b['hit'] for b in base.values()), sum(b['nb'] for b in base.values()), sum(b['fa'] for b in base.values())))
pr('\nR_AT (px) quantiles 0/25/50/75/100 per session; s (grey levels) quantiles:')
for s in SESS:
    RA = [b['R_AT'] for f, b in base.items() if C.session(f) == s]
    if not RA: continue
    SS = [b['s'] for f, b in base.items() if C.session(f) == s]
    pr(f'- {s}: R_AT {np.round(np.percentile(RA, [0, 25, 50, 75, 100]), 1).tolist()}; s {np.round(np.percentile(SS, [0, 25, 50, 75, 100]), 2).tolist()}')
CS = [-8, -4, -2, 2, 4, 8]
for rc, lab in (('R1', 'R = R_AT'), ('R04', 'R = max(0.4 R_AT, 2)')):
    pr(f'\n### {lab}: share of implants answered (n) / median best score at implant (nan = no object; median over implants with an object; [k without object])\n')
    pr('| session | ' + ' | '.join(f'c={c:+d}' for c in CS) + ' |'); pr('|---' * 7 + '|')
    for s in SESS + ['all']:
        line = []
        for c in CS:
            sel = [r for r in recs if r['rc'] == rc and r['c'] == c and (s == 'all' or r['sess'] == s)]
            if not sel: line.append('-'); continue
            k = sum(r['ans'] for r in sel); bs = np.array([r['best'] for r in sel]); nobj = np.isnan(bs).sum()
            med = np.nanmedian(bs) if nobj < len(bs) else np.nan
            line.append(f'{k / len(sel):.2f} ({k}/{len(sel)}) / {med:.2f} [{nobj}]')
        pr(f'| {s} | ' + ' | '.join(line) + ' |')
    pr(f'\nChange in the other answers (answers not within R+2 of an implant) vs baseline, summed over frames; and change in boxes found:\n')
    pr('| session | ' + ' | '.join(f'c={c:+d}' for c in CS) + ' |'); pr('|---' * 7 + '|')
    for s in SESS + ['all']:
        line = []
        for c in CS:
            F = [f for f in base if (s == 'all' or C.session(f) == s) and (rc, c) in base[f].get('runs', {})]
            d = sum(base[f]['runs'][(rc, c)]['other'] - base[f]['n'] for f in F)
            dh = sum(base[f]['runs'][(rc, c)]['hit'] - base[f]['hit'] for f in F)
            line.append(f'{d:+d} answers, {dh:+d} boxes ({len(F)} fr)')
        pr(f'| {s} | ' + ' | '.join(line) + ' |')
pr('\n### Scale: c of the real boxed mines in the grey image ((disc mean - ring median)/s), quantiles 5/25/50/75/95 %\n')
pr('| session | group | n | q05 | q25 | q50 | q75 | q95 | share |c|>=2 | share |c|>=4 |'); pr('|---' * 10 + '|')
for s in SESS + ['all']:
    for grp in ('AP', 'AT'):
        v = np.array([r['c'] for r in realc if r['grp'] == grp and (s == 'all' or r['sess'] == s)])
        if len(v) == 0: continue
        q = np.percentile(v, [5, 25, 50, 75, 95])
        pr(f'| {s} | {grp} | {len(v)} | ' + ' | '.join(f'{x:.1f}' for x in q) + f' | {np.mean(np.abs(v) >= 2):.2f} | {np.mean(np.abs(v) >= 4):.2f} |')
# realised c of implants (same estimator), recomputed for c=+4
rz = {'R1': [], 'R04': []}
for fid in list(base)[:60]:
    for rc in ('R1', 'R04'):
        p = f'{C.OUT}/B/{fid}_rand_{rc}_+4.npz'
        if not os.path.exists(p): continue
        o = np.load(p); g = RUN.frame_params(fid)[5]; G = RUN.implant(g, o['P'], float(o['R']), float(o['A']))[..., 0].astype(float)
        R = float(o['R']); yy, xx = np.mgrid[0:512, 0:640]
        for y, x in o['P']:
            S = 2 * R + 4; b = np.array([y - S / 2, x - S / 2, y + S / 2, x + S / 2])
            disc = (yy - y) ** 2 + (xx - x) ** 2 <= R * R; rm = ring_mask(b, [])
            rz[rc].append((G[disc].mean() - np.median(G[rm])) / float(o['s']))
pr('\nRealised c of the nominal c=+4 implants, same estimator (blur and clipping lower it): ' + '; '.join(f'{rc}: median {np.median(v):.2f}, q10 {np.percentile(v, 10):.2f}, q90 {np.percentile(v, 90):.2f} (n={len(v)})' for rc, v in rz.items() if v))
pr('\n### Pattern implants (R = R_AT, at box centre + d0 * perpendicular to the nearest neighbour)\n')
pr('| session | c | implants | frames | answered | share | answered among those with no baseline answer there | median best score [no object] |'); pr('|---' * 8 + '|')
for c in (4, 8):
    for s in SESS + ['all']:
        sel = [r for r in patrecs if r['c'] == c and (s == 'all' or r['sess'] == s)]
        if not sel: continue
        k = sum(r['ans'] for r in sel); cl = [r for r in sel if not r['base_near']]; kc = sum(r['ans'] for r in cl)
        bs = np.array([r['best'] for r in sel]); med = np.nanmedian(bs) if (~np.isnan(bs)).any() else np.nan
        pr(f'| {s} | +{c} | {len(sel)} | {len(set(r["fid"] for r in sel))} | {k} | {k / len(sel):.2f} | {kc}/{len(cl)} | {med:.2f} [{np.isnan(bs).sum()}] |')
sel = [r for r in recs if r['rc'] == 'R1' and r['c'] in (4, 8)]
pr('\nFor comparison, random (off-pattern) implants R = R_AT: ' + ', '.join(f'c=+{c}: {sum(r["ans"] for r in sel if r["c"] == c)}/{sum(r["c"] == c for r in sel)}' for c in (4, 8)))
open(f'{C.OUT}/tables.md', 'w').write('\n'.join(OUT) + '\n')
