# Reviewer M2, group anatomy, stage 1. python reviews/M2/ga_run.py w01 w02 ... (run from the lab root, PYTHONDONTWRITEBYTECODE=1)
# Runs the final operator (a byte-identical copy of operators/final in /tmp/M2/ga_op, so that nothing can be cached into the lab)
# on the lab's front-end cache work/r2/gr_x1/<w>.pkl, exactly as work/scripts/r2_run.py does, and captures what the operator keeps
# internally: the objects of each image (seed, S, body, area), the single-image groups with their members (operator.analyse),
# the answered groups of each exam (operator.answer, time=True) with members, the candidates and pair scores (views.pairs),
# LOG (registration, registered rule) and DISMISSED (frame rules). -> /tmp/M2/ga/<w>.pkl. Nothing is tuned or changed.
import sys, os, json, pickle, shutil, filecmp, numpy as np
from scipy import ndimage as ndi
SRC = 'operators/final'; OPD = '/tmp/M2/ga_op'
os.makedirs(OPD, exist_ok=True); os.makedirs('/tmp/M2/ga', exist_ok=True)
for f in os.listdir(SRC):
    if f.endswith('.py') and not (os.path.exists(f'{OPD}/{f}') and filecmp.cmp(f'{SRC}/{f}', f'{OPD}/{f}', shallow=False)):
        shutil.copy(f'{SRC}/{f}', f'{OPD}/{f}')
sys.path.insert(0, OPD)
import importlib.util
spec = importlib.util.spec_from_file_location('ga_operator', f'{OPD}/operator.py'); op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
import views
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
CUR = {}; CAP = {}; RES = {}; PAIRS = []
_answer = op.answer; _analyse = op.analyse; _pairs = views.pairs


def summ(g):
    return {k: (np.asarray(v).copy() if isinstance(v, np.ndarray) else v) for k, v in g.items()}


def answer(res, px, vr, key, rnd, time=True):
    CUR['k'] = (rnd, time); RES['res'] = res
    out = _answer(res, px, vr, key, rnd, time=time)
    CAP[(rnd, time)] = {n: [summ(g) for g in L] for n, L in out.items()}
    return out


def pairs(regsA, gA, regsB, gB, tol=views.TOL_V):
    out = _pairs(regsA, gA, regsB, gB, tol)
    PAIRS.append(dict(cur=CUR['k'], A=[(g['cy'], g['cx'], g['score']) for g in regsA], B=[(g['cy'], g['cx'], g['score']) for g in regsB], pr=list(out)))
    return out


op.answer = answer; views.pairs = pairs; op.views = views
for w in sys.argv[1:]:
    CAP.clear(); RES.clear(); PAIRS.clear(); op.LOG.clear(); op.DISMISSED.clear(); op.INFO.clear()
    unit = dict(id='unit', images={im: np.load(f'data/{w}/{im}.npy') for im in IM}, meta={im: json.load(open(f'data/{w}/{im}.json')) for im in IM})
    G = pickle.load(open(f'work/r2/gr_x1/{w}.pkl', 'rb'))

    def cached(a, px=0.07):
        for im in IM:
            if a is unit['images'][im] or (a.shape == unit['images'][im].shape and np.shares_memory(a, unit['images'][im])): return G[im]
        raise KeyError('image not in cache')
    op.grains = cached
    out = op.run(unit)
    res = RES['res']; D = dict(w=w, ans=CAP, pairs=list(PAIRS), log=dict(op.LOG), dismissed=dict(op.DISMISSED), img={})
    for im in IM:
        r = res[im]; o = r['o']; px = float(unit['meta'][im]['pixel_size_mm'])
        lab = out[im]['region_labels']; n = int(lab.max())
        cen = ndi.center_of_mass(lab > 0, lab, range(1, n+1)) if n else []
        tg = np.load(f'data/{w}/{im}_target.npz'); mm = tg['mc_mask'] > 0
        yy = np.clip(np.round(o[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(o[:, 1]).astype(int), 0, mm.shape[1]-1)
        paint = ndi.binary_dilation(mm, iterations=4)[yy, xx].astype(int) if mm.any() else np.zeros(len(o), int)   # objlib.py's rule
        D['img'][im] = dict(px=px, yx=o[:, :2].copy(), S=r['S'].copy(), ib=r['ib'].copy(),
                            A=(r['pl']['A'].copy() if r['pl'] is not None else np.zeros(len(o))), paint=paint, haspaint=bool(mm.any()),
                            single=[summ(g) for g in r['regions']], regs=[(c[0], c[1], float(out[im]['region_scores'][k])) for k, c in enumerate(cen)],
                            mc_max=(np.asarray(out[im]['mc'])[:, 2].copy() if len(out[im]['mc']) else np.zeros(0)))
    pickle.dump(D, open(f'/tmp/M2/ga/{w}.pkl', 'wb'))
    print(w, {im: len(D['img'][im]['regs']) for im in IM}, flush=True)
