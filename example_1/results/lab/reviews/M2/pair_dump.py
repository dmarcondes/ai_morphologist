# Reviewer M2, Part B (1/2). pair_dump.py w : runs the final operator (operators/final, unmodified) on woman w from the lab's
# front-end cache work/r2/gr_x1/<w>.pkl, exactly as work/scripts/r2_run.py does, and records what the operator hands to its
# two-view step: in each call answer(..., time=True) the arguments of views.pairs (the single-image groups of the CC and of
# the MLO image after the time rules, with their single scores, and the two nipple geometries), plus the operator's answer.
# Output: /tmp/M2/pairs/<w>.pkl. Nothing in the operator is changed: the two functions are wrapped and called through.
import sys, os, json, pickle, copy, importlib.util
import numpy as np
LAB = '/lab'; os.chdir(LAB)
OPDIR = 'operators/final'; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
w = sys.argv[1]
sys.path.insert(0, OPDIR)
spec = importlib.util.spec_from_file_location('r2_operator', f'{OPDIR}/operator.py')
op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
unit = dict(id='unit', images={im: np.load(f'data/{w}/{im}.npy') for im in IM}, meta={im: json.load(open(f'data/{w}/{im}.json')) for im in IM})
G = pickle.load(open(f'work/r2/gr_x1/{w}.pkl', 'rb'))
def cached(a, px=0.07):                                   # as in r2_run.py
    for im in IM:
        if a is unit['images'][im] or (a.shape == unit['images'][im].shape and np.shares_memory(a, unit['images'][im])): return G[im]
    raise KeyError('image not in cache')
op.grains = cached
REC = dict(calls=[], answers={}, groups={})
_an = op.analyse; _seq = iter(IM)
def analyse(a, px, local=True):                           # images are analysed in the order of unit['images'] (IM)
    r = _an(a, px, local); REC['groups'][next(_seq)] = [(g['cy'], g['cx'], g['score']) for g in r['regions']]; return r
op.analyse = analyse
STATE = {}
_pairs = op.views.pairs
KEEP = ('cy', 'cx', 'score', 'final', 'r', 'rd', 's', 'k', 'mu')
def pairs(regsA, gA, regsB, gB, tol=op.views.TOL_V):
    out = _pairs(regsA, gA, regsB, gB, tol)
    if STATE.get('time'):
        REC['calls'].append(dict(rnd=STATE['rnd'], A=[{k: g[k] for k in KEEP if k in g} for g in regsA],
                                 B=[{k: g[k] for k in KEEP if k in g} for g in regsB],
                                 gA=copy.deepcopy(gA), gB=copy.deepcopy(gB), pairs=list(out)))
    return out
op.views.pairs = pairs
_answer = op.answer
def answer(res, px, vr, key, rnd, time=True):
    STATE.update(rnd=rnd, time=time); out = _answer(res, px, vr, key, rnd, time)
    if time: REC['answers'].update({n: [(g['cy'], g['cx'], g['score'], g['final']) for g in L] for n, L in out.items()})
    STATE.clear(); return out
op.answer = answer
res = op.run(unit)
REC['px'] = {im: float(unit['meta'][im]['pixel_size_mm']) for im in IM}
REC['E_SINGLE'] = op.E_SINGLE; REC['E_PAIR'] = op.E_PAIR; REC['ONE_TO_ONE'] = op.ONE_TO_ONE; REC['TOL_V'] = op.views.TOL_V
REC['RHO_MIN'] = op.RHO_MIN; REC['REGION_THRESHOLD'] = op.REGION_THRESHOLD
REC['final_scores'] = {im: [float(s) for s in res[im]['region_scores']] for im in IM}
# check: the A list of each call is the CC image of its round and B the MLO image (coordinates among that image's groups)
for c in REC['calls']:
    for side, v in (('A', 'CC'), ('B', 'MLO')):
        allg = {(round(g[0], 3), round(g[1], 3)) for g in REC['groups'][f"{v}_{c['rnd']}"]}
        assert all((round(g['cy'], 3), round(g['cx'], 3)) in allg for g in c[side]), (w, c['rnd'], side)
os.makedirs('/tmp/M2/pairs', exist_ok=True)
pickle.dump(REC, open(f'/tmp/M2/pairs/{w}.pkl', 'wb'))
print(w, 'calls', [(c['rnd'], len(c['A']), len(c['B']), len(c['pairs'])) for c in REC['calls']], flush=True)
