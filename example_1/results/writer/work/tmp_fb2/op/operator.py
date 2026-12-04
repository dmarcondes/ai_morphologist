"""Final operator (the lab's operator of round 2, corrected: see CHANGES.md). run(unit) -> per image: mc, region_labels, region_scores, mc_threshold, region_threshold.

Chain (each step is derived in REPORT.tex):
  detect.grains        field, breast (fine mask, clipped border sets), anamorphosis, thin top-hat, grains, additive length contrasts
  particles.objects    score S of each grain (tail scale shrunk to the cell's prior, pooled tail shape); the body of each grain at
                       the sharpest ring of its chain of level sets (body.py); one object per body; 7 families of tests: ln 7
  groups.regions       a-contrario groups of objects (global and local null) in the zone away from the breast edge
  temporal.register_exams   the two exams of a view registered on their own objects (rotation about the nipple and shift), with
                       the number of false alarms of the registration; where it is <= EPS_GROUP:
      Pair.unchanged   a recent group that was there (tested against prior traces placed independently of it) and that shows
                       no more new objects than lost ones: no answer
      Pair.new_bodies  (registration <= EPS_NEW) a body >= A_NEW with no trace in the prior exam is an answer by itself
  temporal.stable, temporal.old   the two time rules in the nipple frames, only where the exams do not register
  views.pairs          groups seen in both views at the same nipple distance are tested as pairs, one to one (null: independent views)
  groups.members       the objects of a significant group are calcifications down to the score at which the nulls expect at
                       most one object in its disc (mu <= 1): their score is ln 7 - ln mu
No trained model: every constant is a parameter of the image model (see the report, section "Constants")."""
if __name__ == 'operator':            # imported under the name of the standard module before it was loaded: the library asks this file for its names
    from _operator import *
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from detect import grains, C
from particles import objects
import groups
import temporal
import views

N_CELLS = 7                           # families of object tests per image: octaves 0-1 x three lengths, and the sharpness of the body
MC_THRESHOLD = math.log(N_CELLS)      # S >= ln 7: at most one false calcification expected per image under the nulls
E_SINGLE = 0.5                        # expected false groups per exam (two images) allowed to the single-view tests
E_PAIR = 0.5                          # ... and to the two-view pairs: one false group per woman under the nulls in all
MU_MAX = 1.0                          # members of a significant group are calcifications down to the score at which the nulls expect one particle in its disc
INFO = {}                             # per image: the significant groups (before the stability rule) with k, mu, s, r: for the logs
REGION_THRESHOLD = 0.0                # final region score = -log10 of (expected number of false groups / its allowance)
S_GROUP = -3.0                        # particles entering the group tests (lowest threshold of groups.THS)
D_ZONE = 6.0                          # mm: peripheral band excluded from the group tests
ONE_TO_ONE = True                     # K11: a group of one view is paired with at most one group of the other view
RHO_MIN = 2.0                         # mm: minimal radius of the disc drawn for a region
E_NEW = 0.5                           # expected false new bodies per exam allowed to the test of the single new body (K10)
REGISTERED = True                     # K8/K9: the group rule under the registration of the two exams
NEW_BODY = True                       # K10
LOG = {}                              # per recent image: the registration, the time tests of its groups, the new bodies
FRAME_RULES = 'unregistered'               # the two time rules of round 1 in the nipple frames (stable, old): 'always', 'unregistered' (only where the exams do not register), 'never'
DISMISSED = {}                        # per recent image: the groups dismissed by them (rule, y, x, score): for the logs


def analyse(a, px, local=True):
    """one image -> dict(o, S, alive, regions): o = the objects (one row each, particles.objects), regions = list of
    dict(cy, cx (px), score, r, s, k)."""
    gr, geo = grains(a, px=px)
    if len(gr) == 0: return dict(o=gr, S=np.zeros(0), alive=np.zeros(0, bool), regions=[], geo=geo, ib=np.zeros(0, np.int64), pl=None)
    o, S, ib = objects(gr, geo)
    pl = temporal.places(o, ib, geo['bodies'], geo, px); pl['S'] = S; pl['geo'] = geo
    alive = np.ones(len(o), bool)
    Z = geo['d'] >= D_ZONE; q = geo['q']; off = np.array(geo['off'], float)
    g = (S >= S_GROUP) & (o[:, C['dskin']] >= D_ZONE); gi = np.nonzero(g)[0]
    P = (o[g][:, :2]-off+0.5)*px
    rg = groups.regions(P, S[g], Z, q, local=local, mu_max=MU_MAX)
    regs = [dict(cy=float(r['cen'][0]/px-0.5+off[0]), cx=float(r['cen'][1]/px-0.5+off[1]), score=-r['lp'], r=r['r'], s=r['s'],
                 k=r['k'], mu=r['mu'], mem=gi[r['mem']], cal=gi[r['cal']], mu1=r['mu1'],
                 rd=float(np.hypot(*(P[r['mem']]-r['cen']).T).max())) for r in rg]   # rd: the members' reach from their centroid
    return dict(o=o, S=S, alive=alive, regions=regs, geo=geo, ib=ib, pl=pl)


def draw(shape, regs, px):
    """label image: region k = the disc around the centroid of its members that reaches the farthest member (region and members on
    one disc, K19), at least RHO_MIN, limited so that the discs are disjoint and inside the image (the centroid of the drawn region
    is the centroid of the group)."""
    lab = np.zeros(shape, np.int32)
    cen = np.array([[r['cy'], r['cx']] for r in regs]).reshape(-1, 2)
    for i, r in enumerate(regs):
        rho = max(r.get('rd', r['r']), RHO_MIN)/px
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
    cand = {}; pairs = {}
    for n in names:
        regs = [dict(g) for g in res[n]['regions']]
        pr = res.get(key.get((vr[n][0], 'prior'))) if (time and rnd == 'recent') else None
        if pr is not None and res[n]['pl'] is not None and pr['pl'] is not None and (REGISTERED or NEW_BODY):
            R, Q = res[n]['pl'], pr['pl']                           # the two exams registered on their common objects
            reg = temporal.register_exams(R['P'], R['S'], Q['P'], Q['S'], temporal.breast_area(pr['geo'])) if len(R['P']) and len(Q['P']) else None
            LOG[n] = dict(reg=None if reg is None else (reg['nfa'], reg['m'], float(reg['alpha']), tuple(reg['t'])), groups=[], new=[])
            if reg is not None and reg['nfa'] <= temporal.EPS_GROUP: pairs[n] = (temporal.Pair(R, Q, reg), reg['nfa'])
        if pr is not None and regs and (FRAME_RULES == 'always' or (FRAME_RULES == 'unregistered' and n not in pairs)):
            fr = temporal.frame(res[n]['geo'], px[n]); fp = temporal.frame(pr['geo'], px[key[(vr[n][0], 'prior')]])
            st = [temporal.stable(g, fr, pr['regions'], fp) for g in regs]   # time, in the nipple frames: stable groups are not answers
            DISMISSED.setdefault(n, []).extend(('stable', g['cy'], g['cx'], g['score']) for g, t in zip(regs, st) if t)
            regs = [g for g, t in zip(regs, st) if not t]
            if fp is not None and regs and len(pr['o']):             # ... nor are old groups that have not increased
                pp = px[key[(vr[n][0], 'prior')]]; sel = pr['alive'] & (pr['S'] >= S_GROUP)
                Q = temporal.points(pr['geo'], pp, pr['o'][sel][:, :2]); SQ = pr['S'][sel]; G, cell = temporal.breast_points(pr['geo'])
                st = [temporal.old(temporal.points(res[n]['geo'], px[n], res[n]['o'][g['mem']][:, :2]), res[n]['S'][g['mem']], Q, SQ, G, cell) for g in regs]
                DISMISSED.setdefault(n, []).extend(('old', g['cy'], g['cx'], g['score']) for g, t in zip(regs, st) if t)
                regs = [g for g, t in zip(regs, st) if not t]
        if n in pairs and REGISTERED and regs:                       # ... nor groups that were there and show no more new objects than lost ones
            keep = []
            for g in regs:
                Pm = res[n]['pl']['P'][g['mem']]; c = temporal.points(res[n]['geo'], px[n], [[g['cy'], g['cx']]])[0]
                un, t = pairs[n][0].unchanged(c, max(g['r'], float(np.hypot(*(Pm-c).T).max())), g['s'])
                LOG[n]['groups'].append((g['cy'], g['cx'], g['score'], un, t))
                if not un: keep.append(g)
            regs = keep
        cand[n] = regs
    e1 = E_SINGLE if len(names) > 1 else E_SINGLE+E_PAIR
    for n in names:
        for g in cand[n]: g['final'] = g['score']-math.log10(len(names)/e1)
    for i, na in enumerate(names):                                   # two views
        for nb in names[i+1:]:
            if vr[na][0] == vr[nb][0]: continue
            ga = views.geometry(res[na]['geo'], px[na], D_ZONE); gb = views.geometry(res[nb]['geo'], px[nb], D_ZONE)
            pr = sorted(views.pairs(cand[na], ga, cand[nb], gb), key=lambda t: -t[2])
            ua = set(); ub = set()
            for ia, ib, sc in pr:                                    # most significant pair first; a group is one object, in one pair
                if ONE_TO_ONE and (ia in ua or ib in ub): continue
                ua.add(ia); ub.add(ib)
                sc -= math.log10(1/E_PAIR)
                cand[na][ia]['final'] = max(cand[na][ia]['final'], sc); cand[nb][ib]['final'] = max(cand[nb][ib]['final'], sc)
    out = {n: [g for g in cand[n] if g['final'] >= REGION_THRESHOLD] for n in names}
    for n in names:                                                  # K10: the single new body, under a strict registration
        if not (NEW_BODY and n in pairs and pairs[n][1] <= temporal.EPS_NEW): continue
        idx, nt = pairs[n][0].new_bodies(MC_THRESHOLD); pl = res[n]['pl']
        for i in idx:
            sc = -math.log10(nt*temporal.Q_NEW/(E_NEW/2)); cy, cx = float(pl['c'][i, 0]), float(pl['c'][i, 1])
            near = any(math.hypot(g['cy']-cy, g['cx']-cx)*px[n] <= groups.SUP for g in out[n])
            LOG[n]['new'].append((cy, cx, float(pl['A'][i]), sc, near))
            if sc >= REGION_THRESHOLD and not near:
                out[n].append(dict(cy=cy, cx=cx, score=sc, final=sc, r=float(pl['rad'][i]), s=float(pl['S'][i]), k=1, mu=nt*temporal.Q_NEW,
                                   mem=np.array([i]), cal=np.zeros(0, int), mu1=np.nan))
    return out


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
                    Sm = S.copy()                                # members of a significant group: score ln 7 - ln mu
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
