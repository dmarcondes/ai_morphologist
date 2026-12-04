"""E3 stress: implant row 'thermal, AT size' (random placement, 73 frames = every 3rd) from the E3 re-runs
(/tmp/revE3/stress/out/imp_th_*.pkl), scored with E3_stress_eval.match: each implant appended to the frame's boxes as
the square [y-r, x-r, y+r, x+r] (as the lab's run_instruments.score_implants), one-to-one, best score first; an implant
is found if an answer is assigned to it. Rules 'problem' (Euclidean <= 2 px from the square) and 'lab' (Chebyshev).
Half-detection contrast: first crossing of share 0.5, linear in log2|c| (linear in c from 0), as run_instruments.half_contrast.
usage: python3 -B reviews/E3_stress_implants.py
"""
import os, sys, pickle, importlib.util
sys.dont_write_bytecode = True
import numpy as np
LAB = '/lab'; OUT = '/tmp/revE3/stress/out'
spec = importlib.util.spec_from_file_location('e3eval', os.path.join(LAB, 'reviews', 'E3_stress_eval.py'))
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
CS = [0, 4, 8, 16, 32, -8, -16]
REP = {4: 0.01, 8: 0.25, 16: 0.66, 32: 0.77, -8: 0.22, -16: 0.66}

def setname(c): return 'imp_th_0' if c == 0 else 'imp_th_at_%+d' % c

def half(pts):
    pts = sorted(pts)
    if pts[0][1] >= 0.5: return '<=%g' % pts[0][0]
    for (c0, s0), (c1, s1) in zip(pts[:-1], pts[1:]):
        if s0 < 0.5 <= s1:
            f = (0.5 - s0) / (s1 - s0)
            return '%.1f' % (c0 + f * (c1 - c0)) if c0 <= 0 else '%.1f' % (2 ** (np.log2(c0) + f * (np.log2(c1) - np.log2(c0))))
    return '>%g' % pts[-1][0]

def main():
    share = {r: {} for r in ('problem', 'lab')}
    print('| c | frames | placed | found (problem rule) | share | found (lab rule) | share | morning/noon/afternoon share (problem) | real AP/AT/FA | rows identical to stored | report share |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    for c in CS:
        s = setname(c); p = os.path.join(OUT, s + '.pkl')
        if not os.path.exists(p): print('| %+d | missing |' % c); continue
        D = pickle.load(open(p, 'rb'))
        Z = np.load(os.path.join(LAB, 'work', 'r3', 'runs', 'final_r3', s + '.npz'))
        same = sum(np.array_equal(v['mines'], Z[f]) for f, v in D.items() if f in Z.files)
        acc = {r: dict(placed=0, found=0, **{q: [0, 0] for q in E.SES}) for r in share}; real = [0, 0, 0]
        for fid, v in sorted(D.items()):
            imp = v['info']['implants']; B, cl = E.gt(fid)
            sq = np.array([[y - r, x - r, y + r, x + r] for y, x, r in imp], float).reshape(-1, 4)
            ext = np.vstack([B, sq]); m = np.asarray(v['mines'], float); m = m[m[:, 2] >= v['thr']]
            cr = E.count(v['mines'], v['thr'], fid); real[0] += cr['ap']; real[1] += cr['at']; real[2] += cr['fa']
            for r in share:
                a, tk = E.match(m, ext, r); f = int(tk[len(B):].sum())
                acc[r]['placed'] += len(imp); acc[r]['found'] += f
                acc[r][E.session_of(fid)][0] += f; acc[r][E.session_of(fid)][1] += len(imp)
        for r in share: share[r][c] = acc[r]['found'] / acc[r]['placed']
        a, b = acc['problem'], acc['lab']
        print('| %+d | %d | %d | %d | %.2f | %d | %.2f | %s | %d / %d / %d | %d of %d | %s |' % (
            c, len(D), a['placed'], a['found'], share['problem'][c], b['found'], share['lab'][c],
            ' / '.join('%.2f' % (a[q][0] / a[q][1]) for q in E.SES), *real, same, len(D), REP.get(c, '-')))
    for r in share:
        S = share[r]
        if len(S) < len(CS): continue
        w = half([(abs(c), S[c]) for c in CS if c >= 0]); k = half([(abs(c), S[c]) for c in CS if c <= 0])
        print('half-detection contrast, rule %s: warm %s, cold %s (report 12.2, cold 12.4)' % (r, w, k))

if __name__ == '__main__':
    main()
