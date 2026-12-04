"""Final operator. run(unit) -> per image: mc, region_labels, region_scores, mc_threshold, region_threshold.

Chain (each step is derived in reports/FINAL_REPORT.md):
  detect.grains        field, breast, anamorphosis, thin top-hat, grains, length contrasts, bodies
  particles.particles  a-contrario score S of each grain; one particle per calcified object; size-class prior
  groups.regions       a-contrario groups of particles (global and local null) in the zone away from the breast edge
  temporal.stable      a recent group that the prior exam of the same view shows at least as significant is stable: no answer
  temporal.old         a recent group whose members are all in the prior exam (matched constellation) and have not increased: no answer
  views.pairs          groups seen in both views at the same nipple distance are tested as pairs (null: independent views)
  groups.members       the particles of a significant group (stable or not) are calcifications down to the score at which
                       the nulls expect at most one particle in its disc (mu <= 1): their score is ln 12 - ln mu
No trained model: every constant is a parameter of the image model (see the report, section "Constants")."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from detect import grains, C
from particles import particles, evidence
import groups
import temporal
import views

N_CELLS = 12                          # octaves x lengths: families of grain tests per image
MC_THRESHOLD = math.log(N_CELLS)      # S >= ln 12: at most one false calcification expected per image under the null
E_SINGLE = 0.5                        # expected false groups per exam (two images) allowed to the single-view tests
E_PAIR = 0.5                          # ... and to the two-view pairs: one false group per woman under the nulls in all
MU_MAX = 1.0                          # members of a significant group are calcifications down to the score at which the nulls expect one particle in its disc
INFO = {}                             # per image: the significant groups (before the stability rule) with k, mu, s, r: for the logs
REGION_THRESHOLD = 0.0                # final region score = -log10 of (expected number of false groups / its allowance)
S_GROUP = -3.0                        # particles entering the group tests (lowest threshold of groups.THS)
D_ZONE = 6.0                          # mm: peripheral band excluded from the group tests
RHO_MIN = 2.0                         # mm: minimal radius of the disc drawn for a region


def analyse(a, px, local=True, same='res', cross='sig'):
    """one image -> dict(o, S, alive, regions): regions = list of dict(cy, cx (px), score, r, s, k)."""
    o, geo = grains(a, px=px)
    if len(o) == 0: return dict(o=o, S=np.zeros(0), alive=np.zeros(0, bool), regions=[], geo=geo)
    S, alive, fits = particles(o, same=same, cross=cross)
    S = evidence(o, S)
    Z = geo['d'] >= D_ZONE; q = geo['q']; off = np.array(geo['off'], float)
    g = alive & (S >= S_GROUP) & (o[:, C['dskin']] >= D_ZONE); gi = np.nonzero(g)[0]
    P = (o[g][:, :2]-off+0.5)*px
    rg = groups.regions(P, S[g], Z, q, local=local, mu_max=MU_MAX)
    regs = [dict(cy=float(r['cen'][0]/px-0.5+off[0]), cx=float(r['cen'][1]/px-0.5+off[1]), score=-r['lp'], r=r['r'], s=r['s'],
                 k=r['k'], mu=r['mu'], mem=gi[r['mem']], cal=gi[r['cal']], mu1=r['mu1']) for r in rg]
    return dict(o=o, S=S, alive=alive, regions=regs, geo=geo)


def draw(shape, regs, px):
    """label image: region k = disc around its centroid, radius = max(r, RHO_MIN) limited so that the discs are
    disjoint and inside the image (the centroid of the drawn region is the centroid of the group)."""
    lab = np.zeros(shape, np.int32)
    cen = np.array([[r['cy'], r['cx']] for r in regs]).reshape(-1, 2)
    for i, r in enumerate(regs):
        rho = max(r['r'], RHO_MIN)/px
        if len(regs) > 1:
            d = np.hypot(*(cen-cen[i]).T); d[i] = np.inf
            rho = min(rho, d.min()/2-1)
        cy, cx = r['cy'], r['cx']
        rho = max(3.0, min(rho, cy, cx, shape[0]-1-cy, shape[1]-1-cx))
        y0, y1 = max(int(cy-rho), 0), min(int(cy+rho)+2, shape[0]); x0, x1 = max(int(cx-rho), 0), min(int(cx+rho)+2, shape[1])
        yy, xx = np.ogrid[y0:y1, x0:x1]
        sub = lab[y0:y1, x0:x1]; sub[((yy-cy)**2+(xx-cx)**2 <= rho*rho) & (sub == 0)] = i+1
    return lab


def _view_round(name, meta):
    v = meta.get('view'); r = meta.get('round')
    if v is None or r is None:
        parts = name.split('_'); v = v or parts[0]; r = r or parts[-1]
    return str(v), str(r)


def answer(res, px, vr, key, rnd, time=True):
    """regions of the exam rnd: dict name -> list of regions with their final score.
    final score = max(a - log10(2 / E_SINGLE), max over partners of a + b - log10 f - log10(1 / E_PAIR)); answer iff >= 0.
    time=False: without the stability rule (a stable group is not an answer region, but it is calcium)."""
    names = [n for n in res if vr[n][1] == rnd and res[n] is not None]
    cand = {}
    for n in names:
        regs = [dict(g) for g in res[n]['regions']]
        pr = res.get(key.get((vr[n][0], 'prior'))) if (time and rnd == 'recent') else None
        if pr is not None and regs:                                  # time: stable groups are not answers
            fr = temporal.frame(res[n]['geo'], px[n]); fp = temporal.frame(pr['geo'], px[key[(vr[n][0], 'prior')]])
            regs = [g for g in regs if not temporal.stable(g, fr, pr['regions'], fp)]
            if fp is not None and regs and len(pr['o']):             # ... nor are old groups that have not increased
                pp = px[key[(vr[n][0], 'prior')]]; sel = pr['alive'] & (pr['S'] >= S_GROUP)
                Q = temporal.points(pr['geo'], pp, pr['o'][sel][:, :2]); SQ = pr['S'][sel]; G, cell = temporal.breast_points(pr['geo'])
                regs = [g for g in regs if not temporal.old(temporal.points(res[n]['geo'], px[n], res[n]['o'][g['mem']][:, :2]),
                                                            res[n]['S'][g['mem']], Q, SQ, G, cell)]
        cand[n] = regs
    e1 = E_SINGLE if len(names) > 1 else E_SINGLE+E_PAIR
    for n in names:
        for g in cand[n]: g['final'] = g['score']-math.log10(len(names)/e1)
    for i, na in enumerate(names):                                   # two views
        for nb in names[i+1:]:
            if vr[na][0] == vr[nb][0]: continue
            ga = views.geometry(res[na]['geo'], px[na], D_ZONE); gb = views.geometry(res[nb]['geo'], px[nb], D_ZONE)
            for ia, ib, sc in views.pairs(cand[na], ga, cand[nb], gb):
                sc -= math.log10(1/E_PAIR)
                cand[na][ia]['final'] = max(cand[na][ia]['final'], sc); cand[nb][ib]['final'] = max(cand[nb][ib]['final'], sc)
    return {n: [g for g in cand[n] if g['final'] >= REGION_THRESHOLD] for n in names}


def run(unit):
    out = {}; res = {}; px = {}; vr = {}; key = {}
    for name, a in unit['images'].items():
        px[name] = float(unit['meta'][name]['pixel_size_mm']); vr[name] = _view_round(name, unit['meta'][name]); key[vr[name]] = name
        try:
            res[name] = analyse(np.asarray(a), px[name])
        except Exception as e:                                   # never leave a woman without an answer
            print(f'operator: {name}: {type(e).__name__}: {e}', file=sys.stderr)
            res[name] = None
    ans = {}; calc = {}
    for rnd in sorted({r for (_, r) in vr.values()}):
        try:
            ans.update(answer(res, px, vr, key, rnd))
            calc.update(answer(res, px, vr, key, rnd, time=False))
        except Exception as e:
            print(f'operator: exam {rnd}: {type(e).__name__}: {e}', file=sys.stderr)
    for name, a in unit['images'].items():
        rs = res[name]
        mc = np.zeros((0, 3)); lab = np.zeros(a.shape, np.int32); scores = np.zeros(0)
        try:
            if rs is not None:
                o, S, alive = rs['o'], rs['S'], rs['alive']
                if len(o):
                    Sm = S.copy()                                # members of a significant group: score ln 12 - ln mu
                    for g in calc.get(name, []):
                        if len(g['cal']): Sm[g['cal']] = np.maximum(Sm[g['cal']], MC_THRESHOLD-math.log(max(g['mu1'], 1e-3)))
                    mc = np.column_stack([o[alive, 0], o[alive, 1], Sm[alive]])
                    INFO[name] = [(g['cy'], g['cx'], g['final'], g['k'], g['mu'], g['s'], g['r'], len(g['cal']), g['mu1'],
                                   int((S[g['cal']] < MC_THRESHOLD).sum())) for g in calc.get(name, [])]
                regs = ans.get(name, [])
                lab = draw(a.shape, regs, px[name]); scores = np.array([g['final'] for g in regs], float)
        except Exception as e:
            print(f'operator: {name}: {type(e).__name__}: {e}', file=sys.stderr)
            lab = np.zeros(a.shape, np.int32); scores = np.zeros(0)
        out[name] = dict(mc=mc, region_labels=lab, region_scores=scores,
                         mc_threshold=MC_THRESHOLD, region_threshold=REGION_THRESHOLD)
    return out
