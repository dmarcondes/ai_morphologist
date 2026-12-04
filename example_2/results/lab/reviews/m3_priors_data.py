"""Reviewer M round 3: re-run stages A and C of work/r3/chain.py (cache fin2, cfg_final5 = cfg_pl_founder) in memory,
call hyper.cand_priors / hyper.obj_priors, and extract the per-mine data they use. Writes only /tmp/revM3/priors/data.pkl.
  OMP_NUM_THREADS=1 python3 reviews/m3_priors_data.py"""
import os, sys, pickle, numpy as np
os.environ['OMP_NUM_THREADS'] = '1'
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'work', 'r3')); import lab, hyper, labels
OUT = '/tmp/revM3/priors'; os.makedirs(OUT, exist_ok=True)
cfg = pickle.load(open(os.path.join(ROOT, 'work/r3/cache/cfg_final5.pkl'), 'rb'))
mines = (cfg['mines_shape'], cfg['mines_rate']); fids = lab.FIDS; which = 'r3'
G = len([st for sens in lab.params(cfg)['sensors'] for st in sens])
# stage A exactly as chain.estimate
A = dict(cfg, prior_a=((1.5, 5.0),) * G, prior_q=((1.5, 1.5),) * G, unit_c=1.0, mines_shape=mines[0], mines_rate=mines[1], object_level='max', spacing_mode='none', scale=None)
resA = lab.run('fin2', A, nproc=3, keep=True); prA, infoA = hyper.cand_priors(resA, fids, which)
print('A', infoA['frames'], prA, infoA['moments'])
# per-mine data (copy of the cand_priors loop)
lt = labels.layout(which); cand = []
for f in fids:
    if not lt.registered(f): continue
    c = resA[f]['cand']; um = resA[f]['par']['um']; pts = hyper.site_points(f, which)
    if len(pts) < 4: continue
    U = np.zeros((len(pts), G)); UM = np.zeros((len(pts), G)); sc = c['U'].sum(1); got = np.zeros(len(pts), bool)
    for i, (kind, g) in enumerate(pts):
        j = hyper._pick(kind, g, c['y'], c['x'], sc)
        if j >= 0: U[i] = c['U'][j]; UM[i] = um[c['band'][j]]; got[i] = True
    cand.append(dict(f=f, s=lab.session(f), U=U, UM=UM, got=got))
del resA
# stage C exactly as chain.estimate (cfg already carries the stage A/B estimates)
C = dict(cfg, object_level='level3', obj_prior_a=(1.5, 5.0), obj_prior_q=(1.5, 1.5), obj_nlaw=None, obj_mines=mines, spacing_mode='none')
resC = lab.run('fin2', C, nproc=3, keep=True); prC, infoC = hyper.obj_priors(resC, fids, which)
print('C', infoC['frames'], prC['obj_prior_a'], prC['obj_prior_q'], infoC['moments'])
obj = []
for f in fids:
    if not lt.registered(f): continue
    r = resC[f]; O = r['obj']; pts = hyper.site_points(f, which)
    if len(pts) < 4: continue
    z = np.zeros(len(pts)); got = np.zeros(len(pts), bool)
    for i, (kind, g) in enumerate(pts):
        j = hyper._pick(kind, g, r['y'], r['x'], O['z'])
        if j >= 0: z[i] = O['z'][j]; got[i] = True
    obj.append(dict(f=f, s=lab.session(f), z=z, got=got))
pickle.dump(dict(cand=cand, obj=obj, prA=prA, infoA=infoA, prC={k: prC[k] for k in ('obj_prior_a', 'obj_prior_q')}, infoC={k: infoC[k] for k in ('frames', 'moments')},
                 model_params=dict(prior_a=cfg['prior_a'], prior_q=cfg['prior_q'], obj_prior_a=cfg['obj_prior_a'], obj_prior_q=cfg['obj_prior_q'])), open(OUT + '/data.pkl', 'wb'))
print('saved', OUT + '/data.pkl')
