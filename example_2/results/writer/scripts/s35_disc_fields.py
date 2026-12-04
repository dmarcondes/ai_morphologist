"""The two visible fields on a synthetic disc bounded by an edge and on a thin ring, with the operator's own functions:
ring alignment at the centre of the body, at the radius of the body, for the edge field (structure tensor) and the line field
(squared Hessian) separately. Body of contrast 40 grey levels on noise of sd 6, one channel copied to three, 256 x 256.
After the reviewer's writer_review/own/disc_line_field.py. usage: s35_disc_fields.py <operator dir>"""
import numpy as np, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
M = load_model(sys.argv[1]); P = M.PARAMS; rng = np.random.default_rng(0); H = W = 256; yy, xx = np.mgrid[0:H, 0:W]; rho = np.hypot(yy - 128, xx - 128)
_ra = lambda a: a[0] if isinstance(a, tuple) else a
print('radius   disc with an edge: edge field, line field    thin ring (1.5 px): edge field, line field   [alignment at the centre, nats]')
for r in P['radii'][[1, 3, 5, 7, 9]]:
    row = '%6.2f' % r
    for body in ((rho <= r).astype(float), (np.abs(rho - r) <= 0.75).astype(float)):
        im = 100 + 40 * body + rng.normal(0, 6, (H, W)); ch = [im.astype(np.float32)] * 3; cv = M.Conv((H, W), int(2.5 * P['radii'].max()) + 4)
        e1, e2 = M.orientation_field(ch, P['sigma_v'], P['w_cap']); l1, l2 = M.line_field(ch, P['sigma_v'], P['w_cap'])
        ae = _ra(M.ring_alignment(cv, cv.fft(e1), cv.fft(e2), r, P['ring_hw']))[128, 128]; al = _ra(M.ring_alignment(cv, cv.fft(l1), cv.fft(l2), r, P['ring_hw']))[128, 128]
        row += '        %+.2f      %+.2f       ' % (ae, al)
    print(row)
