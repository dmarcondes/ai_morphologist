"""The operator's own group test at the target regions of the sealed test that were not found.

    python3 -B test_missed_groups.py          -> work/test_missed_groups.txt

For each target not found (work/test_errors.pkl, written by test_errors.py) the tables of test_recent.py are read and
the group step of the operator is repeated on them with groups.best_discs and groups.disc_areas, unchanged:
  first pass : the smallest NFA of a disc centred on an object of the target, among all objects of the zone, with the
               two nulls (as the operator) and with the global null alone;
  selection  : the greedy selection of groups.regions is followed step by step (same calls; the result is checked
               against the groups the operator saved), and for each object of the target the step at which it leaves
               the selection is recorded: member of a group, cleared within max(10 mm, r) of a group, or never taken.
The objects of a target are those with S >= -3 in the zone within 2 mm of the target region."""
import sys, os, json, pickle, math
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from run_one import load_operator          # noqa: E402

REC = os.path.join(WR, 'work', 'test', 'recent'); CASES = os.path.join(WR, 'test', 'cases')
OUT = open(os.path.join(WR, 'work', 'test_missed_groups.txt'), 'w')


def P(*a):
    s = ' '.join(str(x) for x in a); print(s); OUT.write(s+'\n')


def main():
    op = load_operator(os.path.join(WR, 'operator')); G = sys.modules['groups']
    C = {c: i for i, c in enumerate(json.load(open(os.path.join(REC, 'columns.json')))['COLS'])}
    miss = pickle.load(open(os.path.join(WR, 'work', 'test_errors.pkl'), 'rb'))['miss']
    P('target regions not found: the group test of the operator on the objects of the target (S >= -3, zone, within 2 mm of the region)')
    for q in miss:
        w, n, j = q['w'], q['n'], q['j']; px = q['px']
        I = pickle.load(open(os.path.join(REC, w, 'internals.pkl'), 'rb')); r = I[n]; o, S, geo = r['o'], r['S'], r['geo']
        tm = np.load(os.path.join(CASES, w, n+'_target.npz'))['region_mask']; tl, _ = ndi.label(tm, np.ones((3, 3))); T = tl == j
        Dt = ndi.distance_transform_edt(~T)*px
        Z = geo['d'] >= op.D_ZONE; qg = geo['q']; off = np.array(geo['off'], float)
        g = (S >= op.S_GROUP) & (o[:, C['dskin']] >= op.D_ZONE); gi = np.nonzero(g)[0]
        Pm = (o[g][:, :2]-off+0.5)*px; Sg = S[g]
        yy = np.clip(np.round(o[g][:, 0]).astype(int), 0, T.shape[0]-1); xx = np.clip(np.round(o[g][:, 1]).astype(int), 0, T.shape[1]-1)
        tgt = np.nonzero(Dt[yy, xx] <= 2.0)[0]
        head = f"{w} {n.split('_')[0]} #{j}: {len(tgt)} objects"
        if len(tgt) < G.KMIN:
            P(head+f' (fewer than {G.KMIN}: no test can hold the target alone)')
        areas = G.disc_areas(Z, qg, tuple(G.RADII)+(G.RLOC,))
        if len(tgt):
            both = G.best_discs(Pm, Sg, Z, qg, areas, local=True); glob_ = G.best_discs(Pm, Sg, Z, qg, areas, local=False)
            ib = tgt[np.argmin(both[tgt, 0])]; ig = tgt[np.argmin(glob_[tgt, 0])]
            fb = both[ib]; fg = glob_[ig]
            P(head+f"; first pass, two nulls: NFA {10**fb[0]:.3g} (r {fb[1]} s {fb[2]} k {fb[3]:.0f} expected {fb[4]:.2f}); "
              f"global null alone: NFA {10**fg[0]:.3g} (r {fg[1]} s {fg[2]} k {fg[3]:.0f})")
            # the local null at these two discs: m = objects with S >= s within RLOC of the centre (the disc's own included)
            for name, i, f in (('two nulls', ib, fb), ('global null alone', ig, fg)):
                near = (np.hypot(*(Pm-Pm[i]).T) <= G.RLOC) & (Sg >= f[2]); own = np.zeros(len(Pm), bool); own[tgt] = True
                P(f"    local null at the disc of '{name}': {int(near.sum())} objects with S >= {f[2]} within {G.RLOC:g} mm of its centre, "
                  f"{int((near & own).sum())} of them objects of this target")
        # the greedy selection, followed
        out = []; alive = np.ones(len(Pm), bool); fate = {int(i): 'never taken' for i in tgt}; step = 0
        while alive.sum() >= G.KMIN:
            idx = np.nonzero(alive)[0]
            res = G.best_discs(Pm[idx], Sg[idx], Z, qg, areas, local=True)
            jj = int(np.argmin(res[:, 0]))
            if not res[jj, 0] < 0.0: break
            lp, rr, s, k, mu = res[jj]; c = Pm[idx[jj]]
            mem = idx[(np.hypot(*(Pm[idx]-c).T) <= rr) & (Sg[idx] >= s)]
            cen = Pm[mem].mean(0); kept = all(np.hypot(*(cen-x['cen'])) > G.SUP for x in out); step += 1
            if kept: out.append(dict(cen=cen, lp=float(lp), r=float(rr), s=float(s), k=int(k)))
            cy, cx = cen[0]/px-0.5+off[0], cen[1]/px-0.5+off[1]
            dT = float(Dt[int(np.clip(round(cy), 0, T.shape[0]-1)), int(np.clip(round(cx), 0, T.shape[1]-1))])
            desc = f"step {step}: group NFA {10**lp:.3g} k {k:.0f} r {rr} s {s}, centroid at {dT:.1f} mm from the target, {'kept' if kept else 'not kept (within 15 mm of an earlier group)'}"
            clear = idx[np.hypot(*(Pm[idx]-cen).T) <= max(G.CLEAR, rr)]
            for i in tgt:
                if alive[i] and i in mem: fate[int(i)] = 'member, '+desc
                elif alive[i] and i in clear: fate[int(i)] = 'cleared, '+desc
            alive[clear] = False; alive[mem] = False
        saved = sorted((round(x['cy'], 1), round(x['cx'], 1), round(x['score'], 4)) for x in r['regions'])
        mine = sorted((round(float(x['cen'][0]/px-0.5+off[0]), 1), round(float(x['cen'][1]/px-0.5+off[1]), 1), round(-x['lp'], 4)) for x in out)
        P(f"    selection followed: {len(out)} groups, {'equal to' if saved == mine else 'DIFFERENT FROM'} those the operator saved")
        left = [int(i) for i in tgt if fate[int(i)] == 'never taken']
        fates = {}
        for i in tgt: fates[fate[int(i)]] = fates.get(fate[int(i)], 0)+1
        for f, c in fates.items(): P(f'    {c} object(s): {f}')
        if len(left) >= 1:
            sub = np.nonzero(alive)[0]
            if len(sub) >= G.KMIN:
                res = G.best_discs(Pm[sub], Sg[sub], Z, qg, areas, local=True); pos = {int(i): a for a, i in enumerate(sub)}
                b = min((res[pos[i], 0] for i in left if i in pos), default=np.nan)
                P(f'    after the selection, the smallest NFA of a disc centred on an object of the target that remains: {10**b:.3g}')


if __name__ == '__main__':
    main()
