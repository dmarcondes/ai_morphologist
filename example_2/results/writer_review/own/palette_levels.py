"""Reviewer check: is the display quantised to discrete palette levels that survive the JPEG coding? If so the spacing of the levels
along the scalar s gives ds/dv, i.e. the parametrisation the report says the data cannot give."""
import sys, numpy as np
sys.dont_write_bytecode = True
R = '/lab_writer'
sys.path.insert(0, R + '/writer/scripts/lib')
from common import *
from scipy import ndimage as ndi
for f in ('f0020', 'f0100', 'f0180'):
    lw = np.load(R + '/data/%s/lwir.npy' % f).astype(np.float32); R_, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    s = R_ + G + B * np.clip((G - 160.0) / 60.0, 0, 1)
    # flat pixels: 3x3 neighbourhood with identical colour
    same = np.ones(s.shape, bool)
    for c in range(3): same &= (ndi.maximum_filter(lw[..., c], 3) == ndi.minimum_filter(lw[..., c], 3))
    cols = lw[same].astype(int); uniq, cnt = np.unique(cols, axis=0, return_counts=True)
    allu = np.unique(lw.reshape(-1, 3).astype(int), axis=0)
    print(f, 'pixels in exactly flat 3x3 patches: %d (%.1f%%); distinct colours there: %d; distinct colours in the frame: %d' % (same.sum(), 100 * same.mean(), len(uniq), len(allu)))
    o = np.argsort(-cnt)[:12]; print('   most frequent flat colours:', [tuple(uniq[i]) + (int(cnt[i]),) for i in o[:8]])
