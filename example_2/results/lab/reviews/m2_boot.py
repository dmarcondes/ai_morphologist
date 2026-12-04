"""Paired bootstrap of equal-cost count differences between stored runs (reads stored predictions only).
Outputs to /tmp/revM2/boot/. Run from LAB root."""
import os, sys, pickle
import numpy as np
LAB = '/lab'
os.chdir(LAB)
sys.path.insert(0, LAB + '/work/lib'); sys.path.insert(0, LAB + '/work/r2/layout')
import evalmines as em
import layout_tools as lt

OUT = '/tmp/revM2/boot'; os.makedirs(OUT, exist_ok=True)
FIDS = ['f%04d' % i for i in range(1, 218)]
SESS = np.array([0 if i <= 75 else (1 if i <= 158 else 2) for i in range(1, 218)])
TG = {f: np.load(f'data/{f}/frame_target.npz', allow_pickle=True) for f in FIDS}
REG = {f: lt.registered(f) for f in FIDS}
BS = {f: lt.box_sites(f) for f in FIDS}

PAIRS = [
    (1, 'th2_V7', 'c4_P', 322, 317), (2, 'th2_V6', 'c4_P', 321, 317), (3, 'th2_V1', 'c4_P', 323, 317),
    (4, 'ls_LS2_P', 'c4_P', 343, 317), (5, 'vis2_L3cap', 'c4_P', 302, 317), (6, 'vis2_L0', 'c4_P', 314, 317),
    (7, 'vis2_P2', 'c4_P', 296, 317), (8, 'vis2_D', 'c4_P', 335, 317), (9, 'out_VC', 'c4_P', 316, 317),
    (10, 'c12cov_P_lay', 'c10_P_lay', 298, 291), (11, 'c11_P_lay', 'c10_P_lay', 290, 291),
    (12, 'c12covP2_P_lay', 'c10_P_lay', 289, 291), (13, 'c10_P_lay', 'c9_P_lay', 291, 275),
    (14, 'c10_P_lay', 'c10_P', 291, 326), (15, 'final_r2', 'ROUND1', 291, 322),
    (16, 'c4_P_lay', 'c4_P', None, None), ('17a', 'c7_S_lay', 'c7_P_lay', 281, 274),
    ('17b', 'c7_Sml_lay', 'c7_P_lay', 270, 274),
]
KINDS = ['ap_miss', 'at_miss', 'fa']
_cache = {}


def evalrun(run):
    """-> per-frame array (217,3) of [ap_miss, at_miss, fa], and per-frame taken arrays."""
    if run in _cache: return _cache[run]
    E = np.zeros((217, 3), int); T = []
    if run == 'ROUND1':
        get = lambda f: np.load(f'organiser_runs/round_1/outputs/{f}.npz')['mines']
    else:
        d = np.load(f'work/r2/runs/{run}/dev.npz'); get = lambda f: d[f]
        thr = [float(d[f + '_thr']) for f in FIDS]
        assert max(abs(t) for t in thr) == 0, (run, set(thr))
    for i, f in enumerate(FIDS):
        r = em.count(get(f), 0.0, TG[f]['boxes'], TG[f]['classes'])
        E[i] = [r[k] for k in KINDS]; T.append(r['taken'])
    _cache[run] = (E, T); return E, T


rng = np.random.default_rng(20261128)
B = 2000
# blocks: 10 consecutive frame ids within session
blocks = []
for s in range(3):
    idx = np.where(SESS == s)[0]
    blocks.append([idx[j:j + 10] for j in range(0, len(idx), 10)])
# naive: resample frames within session (stratified) -- also equivalent in spirit; use stratified to keep session mix
naive_draws = [[rng.integers(0, (SESS == s).sum(), size=(B, (SESS == s).sum())) for s in range(3)]]
blk_draws = [rng.integers(0, len(blocks[s]), size=(B, len(blocks[s]))) for s in range(3)]
sess_idx = [np.where(SESS == s)[0] for s in range(3)]


def boot_naive(dv):  # dv (217,4)
    out = np.zeros((B, dv.shape[1]))
    for s in range(3):
        out += dv[sess_idx[s]][naive_draws[0][s]].sum(1)
    return out


def boot_block(dv):
    out = np.zeros((B, dv.shape[1]))
    for s in range(3):
        bsum = np.array([dv[b].sum(0) for b in blocks[s]])  # (nb,4)
        out += bsum[blk_draws[s]].sum(1)
    return out


# site bootstrap draws prepared per session from the site list seen in registered frames
site_list = [sorted({int(q) for f in FIDS if REG[f] and SESS[FIDS.index(f)] == s for q in BS[f] if q >= 0})
             for s in range(3)]
site_draws = [rng.integers(0, len(site_list[s]), size=(B, len(site_list[s]))) for s in range(3)]
nbox_all = sum(len(TG[f]['boxes']) for f in FIDS)
nbox_cov = sum(int((BS[f] >= 0).sum()) for f in FIDS if REG[f])
nreg = sum(REG[f] for f in FIDS)


def site_diff(Tv, Tr):
    """per-site (variant - reference) missed boxes, registered frames, boxes with a site."""
    res = []
    for s in range(3):
        m = {q: 0 for q in site_list[s]}
        for i in sess_idx[s]:
            f = FIDS[i]
            if not REG[f]: continue
            for b, q in enumerate(BS[f]):
                if q < 0: continue
                m[int(q)] += int(~Tv[i][b]) - int(~Tr[i][b])
        res.append(np.array([m[q] for q in site_list[s]]))
    return res


rows = []; lines = []
for pid, v, r, qv, qr in PAIRS:
    Ev, Tv = evalrun(v); Er, Tr = evalrun(r)
    cv, cr = int(Ev.sum()), int(Er.sum())
    dv = np.c_[Ev.sum(1) - Er.sum(1), Ev - Er].astype(float)  # (217,4): total, ap, at, fa
    D = dv.sum(0)
    bn = boot_naive(dv); bb = boot_block(dv)
    persess = np.array([dv[sess_idx[s]].sum(0) for s in range(3)])  # (3,4)
    se3 = persess.std(0, ddof=1) * np.sqrt(3)
    sd = site_diff(Tv, Tr)
    Dsite = sum(x.sum() for x in sd)
    bs = np.zeros(B)
    for s in range(3): bs += sd[s][site_draws[s]].sum(1)
    rows.append(dict(pid=pid, v=v, r=r, cv=cv, cr=cr, qv=qv, qr=qr, D=D, sdn=bn.std(0, ddof=1), sdb=bb.std(0, ddof=1),
                     ci=np.percentile(bb[:, 0], [2.5, 97.5]), pneg=(bb[:, 0] < 0).mean(), ps=persess, se3=se3,
                     Dsite=Dsite, sdsite=bs.std(ddof=1), ci_site=np.percentile(bs, [2.5, 97.5]),
                     nsites_changed=int(sum((x != 0).sum() for x in sd))))

pickle.dump(rows, open(OUT + '/rows.pkl', 'wb'))

# ---- write markdown
L = []
L.append('# Paired bootstrap of equal-cost count differences (script LAB/reviews/m2_boot.py)\n')
L.append(f'Stored predictions at threshold 0, evalmines.count. B={B}, seed 20261128. D = variant - reference. '
         '(a) frames resampled with replacement within session; (b) blocks of 10 consecutive frame ids within session '
         f'(blocks per session: {[len(b) for b in blocks]}; last block of each session shorter); (c) per-session D '
         '(morning/noon/afternoon) and SE3 = sd(3 values) x sqrt(3); (d) misses only: per physical site (variant-reference) '
         f'missed-box difference, sites resampled within session; covers {nbox_cov}/{nbox_all} boxes '
         f'({nreg}/217 registered frames; {sum(len(x) for x in site_list)} sites).\n')
L.append('Reproduction of quoted counts: see column "count v/r (quoted)".\n')
L.append('| # | variant vs reference | count v/r (quoted) | D total | D ap / at / fa | sd (a) | sd (b) | 95% CI (b) | P(D<0) (b) | per-session D (M/N/A) | SE3 | sd (b) ap/at/fa | (d) D miss, sd, 95% CI |')
L.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for x in rows:
    q = f' ({x["qv"]}/{x["qr"]})' if x['qv'] is not None else ' (not quoted)'
    rn = 'round-1 outputs' if x['r'] == 'ROUND1' else x['r']
    D = x['D'].astype(int); ps = x['ps'].astype(int)
    L.append(f'| {x["pid"]} | {x["v"]} vs {rn} | {x["cv"]}/{x["cr"]}{q} | {D[0]:+d} | {D[1]:+d} / {D[2]:+d} / {D[3]:+d} | '
             f'{x["sdn"][0]:.1f} | {x["sdb"][0]:.1f} | [{x["ci"][0]:+.0f}, {x["ci"][1]:+.0f}] | {x["pneg"]:.2f} | '
             f'{ps[0,0]:+d} / {ps[1,0]:+d} / {ps[2,0]:+d} | {x["se3"][0]:.1f} | '
             f'{x["sdb"][1]:.1f} / {x["sdb"][2]:.1f} / {x["sdb"][3]:.1f} | '
             f'{int(x["Dsite"]):+d}, {x["sdsite"]:.1f}, [{x["ci_site"][0]:+.0f}, {x["ci_site"][1]:+.0f}] |')
sdb = np.array([x['sdb'][0] for x in rows])
big = [f'{x["pid"]} ({x["v"]} vs {x["r"]}: D={int(x["D"][0]):+d}, sd {x["sdb"][0]:.1f})' for x in rows
       if abs(x['D'][0]) > 2 * x['sdb'][0]]
flip = [f'{x["pid"]} ({x["v"]}: {"/".join("%+d" % v for v in x["ps"][:, 0].astype(int))})' for x in rows
        if (x['ps'][:, 0] > 0).any() and (x['ps'][:, 0] < 0).any()]
L.append('')
L.append(f'Typical sd of a difference of equal-cost counts under (b): median {np.median(sdb):.1f} (range {sdb.min():.1f}-{sdb.max():.1f}) '
         f'versus a naive (a) median of {np.median([x["sdn"][0] for x in rows]):.1f}.\n')
L.append('Differences exceeding two sd under (b): ' + ('; '.join(big) if big else 'none') + '.\n')
L.append('Differences whose per-session sign changes (some session > 0, another < 0): ' + ('; '.join(flip) if flip else 'none') + '.\n')
open(OUT + '/result.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
