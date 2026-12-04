"""analysis of part2.pkl -> stdout"""
import sys; sys.path.insert(0, '/lab/reviews')
from P2_pattern_lib import *
import pickle
R = pickle.load(open('/tmp/p2/pattern/part2.pkl', 'rb')); F, Lb = load_lab()
fids = sorted(F); SESS = ('morning', 'noon', 'afternoon')
app = [f for f in fids if R[f] is not None]
print(f'applied frames: {len(app)} / {len(fids)}; d0 reproduced (|d0chk-d0|<1e-6) in {sum(abs((R[f]["d0chk"] or -1) - R[f]["d0"]) < 1e-6 for f in app)}')
# ---- check e_ring1 against e_sp, and one-pass counts
for f in app:
    R[f]['lab'] = Lb[f]; R[f]['Ls'] = F[f]['L_sensor']; R[f]['L'] = F[f]['L']; R[f]['sess'] = session(f)
def cat(key, sel):
    return np.concatenate([R[f][key][sel(R[f])] for f in app])
same = cat('e_sp', lambda r: np.ones(len(r['Ls']), bool)); e1 = cat('e_ring1', lambda r: np.ones(len(r['Ls']), bool))
print(f'e_ring1 vs e_sp (all objects of applied frames, n={len(same)}): identical(|diff|<1e-9) share {np.mean(np.abs(same-e1)<1e-9):.4f}, corr {np.corrcoef(same,e1)[0,1]:.4f}, '
      f'median |diff| {np.median(np.abs(same-e1)):.2e}, 99% |diff| {np.percentile(np.abs(same-e1),99):.3f}')
def count(score_fn, by=None):
    tot = {s: np.zeros(3, int) for s in SESS + ('all',)}; sp = {}
    for f in fids:
        b, c = load_target(f); ff = F[f]
        sc = ff['L'] if R[f] is None else score_fn(R[f])
        e = errors(b, c, ff['y'], ff['x'], sc, Lb[f])
        tot[session(f)] += e[:3]; tot['all'] += e[:3]
        for k, v in e[3].items(): sp[k] = sp.get(k, 0) + v
    return tot, sp
def show(name, fn):
    tot, sp = count(fn)
    print(f'  {name:38s} all {tot["all"].tolist()}  ' + '  '.join(f'{s} {tot[s].tolist()}' for s in SESS) +
          f'  | no-box answers by label: 1:{sp[1]} 0:{sp[0]} -1:{sp[-1]} 3:{sp[3]}')
print('\n## error counts [AP missed, AT missed, answers on no box] (frames without the law keep L)')
show('final L (lab)', lambda r: r['L'])
show('one-pass lab law: L_sensor + e_ring1', lambda r: r['Ls'] + r['e_ring1'])
tot, sp = (None, None)
print('  sensors only (all frames L_sensor): see verify (118/107/101)')
for s in (0.15, 0.20):
    for hi in (np.inf, 3.0, 2.0):
        def fn(r, s=s, hi=hi):
            eta = np.where(r['anchor'], 0.103, 0.015)
            el = r[f'e_lat{s:.2f}']
            mix = np.log((1 - eta) * np.exp(el) + eta)
            return r['Ls'] + np.clip(mix, np.log(eta), hi)
        show(f"what-if L''  s={s} hi={hi}", fn)
    # combined: ring one-pass + lattice increment (diagnostic)
print('\n## AUCs (non-anchors, L_sensor in [-6,0), label in {2,1,0})')
feats = ['e_sp', 'e_ring1', 'e_lat0.15', 'e_lat0.20', 'lat15-ring1', 'lat20-ring1', '-hull', 'in_hull0.5', 'in_hull1', '-perp']
def feat(r, k):
    if k == 'lat15-ring1': return r['e_lat0.15'] - r['e_ring1']
    if k == 'lat20-ring1': return r['e_lat0.20'] - r['e_ring1']
    if k == '-hull': return -r['hull']
    if k == 'in_hull0.5': return (r['hull'] <= 0.5).astype(float)
    if k == 'in_hull1': return (r['hull'] <= 1.0).astype(float)
    if k == '-perp': return -r['perp']
    return r[k]
def auc_table(selfn, title):
    print(f'\n# {title}')
    print('  group      ' + ' '.join(f'{k:>12s}' for k in feats) + '   n_pos12 n_pos2 n_neg')
    for g in SESS + ('all',):
        fs = [f for f in app if g == 'all' or R[f]['sess'] == g]
        def get(pos):
            out = {k: [] for k in feats}
            for f in fs:
                r = R[f]; m = selfn(r) & np.isin(r['lab'], pos)
                for k in feats:
                    v = feat(r, k)[m]; v = np.where(np.isneginf(v), -1e6, np.where(np.isposinf(v), 1e6, v)); out[k].extend(v.tolist())
            return out
        P12, P2, N = get([2, 1]), get([2]), get([0])
        print(f'  {g:9s} m12' + ' '.join(f'{auc(P12[k], N[k]):12.3f}' for k in feats) + f'   {len(P12["e_sp"])} {len(P2["e_sp"])} {len(N["e_sp"])}')
        print(f'  {g:9s} m2 ' + ' '.join(f'{auc(P2[k], N[k]):12.3f}' for k in feats))
auc_table(lambda r: (~r['anchor']) & (r['Ls'] >= -6) & (r['Ls'] < 0), 'non-anchors, L_sensor in [-6,0)')
auc_table(lambda r: r['anchor'], 'anchors (L_sensor >= 0), leave-self-out geometry')
print('\n## answers (L >= 0) of applied frames: share outside dilated hull / far from principal strip (leave-self-out for anchors)')
for g in SESS + ('all',):
    fs = [f for f in app if g == 'all' or R[f]['sess'] == g]
    for lab_ in (2, 1, 0, -1):
        h = np.concatenate([R[f]['hull'][(R[f]['L'] >= 0) & (R[f]['lab'] == lab_)] for f in fs])
        p = np.concatenate([R[f]['perp'][(R[f]['L'] >= 0) & (R[f]['lab'] == lab_)] for f in fs])
        if len(h) == 0: continue
        print(f'  {g:9s} label {lab_:2d} n={len(h):5d}  outside hull+0.5d0: {np.mean(h>0.5):.3f}  outside hull+1d0: {np.mean(h>1):.3f}  perp>1.5d0: {np.mean(p>1.5):.3f}  '
              f'perp>1.5 or outside+1: {np.mean((p>1.5)|(h>1)):.3f}  (counts {int(np.sum(h>0.5))}/{int(np.sum(h>1))}/{int(np.sum(p>1.5))})')
