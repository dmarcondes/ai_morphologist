"""P2_body_control.py: threshold-matched control for the what-if (step 4). For score S in {lab L, L' (c5y best1, pop A), L' (best3 nested, pop A)}
answer S >= t for a grid of t; report (AP missed, AT missed, false) at the t whose false count matches given targets, and the min total error."""
import pickle, numpy as np, sys
sys.path.insert(0, 'reviews'); from P2_panel import match
F = pickle.load(open('work/r2/runs/final_r2/full.pkl', 'rb')); W = pickle.load(open('/tmp/p2/body/whatif.pkl', 'rb'))['RES4']
fids = sorted(F); B = {}
for f in fids:
    t = np.load(f'data/{f}/frame_target.npz', allow_pickle=True); B[f] = (t['boxes'], np.array([str(c).startswith('ap') for c in t['classes']]))
def errs(S, t):
    ap = at = fa = 0; st = 0
    for f in fids:
        n = len(F[f]['r']); s = S[st:st + n]; st += n; a = s >= t
        tf, pu = match(B[f][0], np.c_[F[f]['y'][a], F[f]['x'][a], s[a]])
        ap += int(((tf < 0) & B[f][1]).sum()); at += int(((tf < 0) & ~B[f][1]).sum()); fa += int((pu < 0).sum())
    return ap, at, fa
L = np.concatenate([F[f]['L'] for f in fids])
A = 'A (mine = label 2 or 1)'
scores = {'lab L': L, "L' c5y best1": W[(A, 'global best1 c5y')], "L' best3 nested": W[(A, 'best3 nested')]}
grid = np.arange(-3, 4.01, 0.1)
for nm, S in scores.items():
    tab = [(t,) + errs(S, t) for t in grid]
    np.save(f'/tmp/p2/body/control_{nm.replace(" ","_").replace(chr(39),"p")}.npy', np.array(tab))
    best = min(tab, key=lambda r: r[1] + r[2] + r[3])
    print(f'{nm}: at t=0 {errs(S,0)}; min total error over t: t={best[0]:.1f} AP/AT/F={best[1:]} total={sum(best[1:])}')
    for target in (138, 335, 502):
        r = min(tab, key=lambda r: abs(r[3] - target))
        print(f'   false ~{target}: t={r[0]:.1f} AP/AT/F={r[1:]} total misses={r[1]+r[2]}')
