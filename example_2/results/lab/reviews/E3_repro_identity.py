"""E3 item 1: organiser outputs (round_3) vs the lab's runs work/r3/runs/final_r3 (dev.npz, full.pkl) and final5;
also round_2 organiser outputs vs work/r2/runs/final_r2 (the run used by lab.py cmp r2:final_r2)."""
import os, sys, pickle, importlib.util
import numpy as np
sp = importlib.util.spec_from_file_location('e3lib', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'E3_repro_lib.py'))
L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
R = L.ROOT


def cmp_arrays(name, get_other, rnd='round_3', fids=L.FIDS):
    same = 0; diff = []; thr_diff = []
    for f in fids:
        m, t = L.organiser(rnd, f)
        o = get_other(f)
        if o is None:
            diff.append((f, 'missing')); continue
        om, ot = o
        if ot is not None and ot != t:
            thr_diff.append((f, t, ot))
        if om.shape == m.shape and np.array_equal(om, m) and om.tobytes() == m.tobytes():
            same += 1
        else:
            if om.shape != m.shape:
                diff.append((f, 'shape %s vs %s' % (m.shape, om.shape)))
            else:
                diff.append((f, 'max abs diff %.3g, rows differing %d' % (np.abs(om - m).max(), int((om != m).any(1).sum()))))
    print('%-45s frames compared %3d  bit-identical %3d  differing %d  threshold differences %d' % (name, len(fids), same, len(diff), len(thr_diff)))
    for d in diff[:10]: print('    ', d)
    for d in thr_diff[:10]: print('     thr', d)
    return same, diff, thr_diff


d3 = np.load(os.path.join(R, 'work/r3/runs/final_r3/dev.npz'))
fr3 = sorted(k for k in d3.files if not k.endswith('_thr'))
print('final_r3/dev.npz holds %d frames (%s ... %s)' % (len(fr3), fr3[0], fr3[-1]))
cmp_arrays('final_r3/dev.npz', lambda f: (d3[f], float(d3[f + '_thr'])), fids=fr3)
P3 = pickle.load(open(os.path.join(R, 'work/r3/runs/final_r3/full.pkl'), 'rb'))
print('final_r3/full.pkl holds %d frames' % len(P3))
cmp_arrays('final_r3/full.pkl (y,x,L)', lambda f: (np.column_stack([P3[f]['y'], P3[f]['x'], P3[f]['L']]), None) if f in P3 else None)
d5 = np.load(os.path.join(R, 'work/r3/runs/final5/dev.npz'))
cmp_arrays('final5/dev.npz', lambda f: (d5[f], float(d5[f + '_thr'])) if f in d5.files else None)
P5 = pickle.load(open(os.path.join(R, 'work/r3/runs/final5/full.pkl'), 'rb'))
cmp_arrays('final5/full.pkl (y,x,L)', lambda f: (np.column_stack([P5[f]['y'], P5[f]['x'], P5[f]['L']]), None) if f in P5 else None)
P2 = pickle.load(open(os.path.join(R, 'work/r2/runs/final_r2/full.pkl'), 'rb'))
k = 'L' if 'L' in P2['f0001'] else None
print('work/r2/runs/final_r2/full.pkl keys', sorted(P2['f0001'].keys())[:12])
cmp_arrays('round_2 organiser vs work/r2/runs/final_r2/full.pkl', lambda f: (np.column_stack([P2[f]['y'], P2[f]['x'], P2[f][k]]), None) if f in P2 else None, rnd='round_2')
d2 = np.load(os.path.join(R, 'work/r2/runs/final_r2/dev.npz'))
cmp_arrays('round_2 organiser vs work/r2/runs/final_r2/dev.npz', lambda f: (d2[f], float(d2[f + '_thr']) if f + '_thr' in d2.files else None) if f in d2.files else None, rnd='round_2')
# round_3 vs round_2 organiser outputs, for scale
cmp_arrays('round_3 organiser vs round_2 organiser', lambda f: L.organiser('round_2', f))

# final5 in detail: same rows up to order? score differences? answers at threshold the same?
print('\nfinal5 vs organiser round_3, in detail')
nshape = 0; nsame_set = 0; maxdL = 0.0; maxdyx = 0.0; ans_diff = []; flips = 0; ord_same = 0; ans_order_diff = []
for f in L.FIDS:
    m, t = L.organiser('round_3', f); o = d5[f]
    if m.shape != o.shape: nshape += 1; continue
    a = m[np.lexsort((m[:, 1], m[:, 0]))]; b = o[np.lexsort((o[:, 1], o[:, 0]))]
    if np.array_equal(a[:, :2], b[:, :2]):
        nsame_set += 1; maxdL = max(maxdL, float(np.abs(a[:, 2] - b[:, 2]).max()))
        flips += int(((a[:, 2] >= t) != (b[:, 2] >= t)).sum())
        if np.array_equal(m[:, :2], o[:, :2]): ord_same += 1
        ka = m[:, 2] >= t; kb = o[:, 2] >= t
        if not np.array_equal(m[ka, :2], o[kb, :2]): ans_order_diff.append(f)
    else:
        maxdyx = max(maxdyx, float(np.abs(a[:, :2] - b[:, :2]).max()))
    A = {tuple(r) for r in m[m[:, 2] >= t][:, :2]}; B = {tuple(r) for r in o[o[:, 2] >= t][:, :2]}
    if A != B: ans_diff.append(f)
print('frames with different row count %d; frames whose (y,x) sets are identical %d of 217; max |score diff| on those %.3g;'
      ' rows crossing the threshold %d; frames whose (y,x) rows are in the same order %d; frames whose answer rows (score >= thr) differ in order %d; frames with a different answer set (y,x at thr) %d %s'
      % (nshape, nsame_set, maxdL, flips, ord_same, len(ans_order_diff), len(ans_diff), ans_diff[:10]))
