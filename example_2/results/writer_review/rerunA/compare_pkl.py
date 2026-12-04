"""Compare the final answers (`mines`) and offsets `t` of two s04 run directories frame by frame.
usage: python3 -B compare_pkl.py <stored run dir> <re-run dir>"""
import sys, os, pickle
import numpy as np
A, B = sys.argv[1:3]
fr = sorted(f[:-4] for f in os.listdir(A) if f.endswith('.pkl'))
nd = 0; nshape = 0; mx = 0.0; nt = 0; nerr = 0; diffs = []
for f in fr:
    a = pickle.load(open(os.path.join(A, f + '.pkl'), 'rb')); b = pickle.load(open(os.path.join(B, f + '.pkl'), 'rb'))
    ma, mb = np.asarray(a['mines']), np.asarray(b['mines'])
    if ma.shape != mb.shape: nshape += 1; nd += 1; diffs.append((f, 'shape', ma.shape, mb.shape)); continue
    d = float(np.abs(ma - mb).max()) if ma.size else 0.0
    if d > 0: nd += 1; diffs.append((f, 'maxabs', d))
    mx = max(mx, d)
    if tuple(a['t']) != tuple(b['t']): nt += 1
    if tuple(a['err']) != tuple(b['err']): nerr += 1
print('frames compared %d (re-run has %d pkl)' % (len(fr), sum(1 for x in os.listdir(B) if x.endswith('.pkl'))))
print('frames whose mines differ: %d (of which shape differs: %d); max abs difference over frames of equal shape: %g' % (nd, nshape, mx))
print('frames whose offset t differs: %d; frames whose error triple differs: %d' % (nt, nerr))
for x in diffs[:30]: print('  ', x)
