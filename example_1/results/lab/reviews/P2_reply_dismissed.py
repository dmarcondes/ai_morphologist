# Reviewer P, round 2, reply to the rebuttal. The fixed-window amount of P2_dismissed_amount.py (white top-hat of ln(raw+1) by a disc of
# radius R+0.3 mm, summed over a disc of radius R, at the MATCHED place) at the three rightly dismissed groups I had left unmeasured.
# Places matched through the constellation of painted strokes and operator marks of the two exams (listed in the reply):
#   w38 CC  group (1855,2885): recent stroke (1850,2889) 4.02 mm2 <-> prior stroke (1981,2761) 4.44 mm2
#   w38 MLO group (2302,2666): recent stroke (2301,2671) 4.17 mm2 <-> prior stroke (2397,2647) 4.77 mm2
#   w30 CC  group (1348,839):  recent marks about (1345,845)      <-> prior marks about (1460,852)
# Benign spread of the ln ratio over the lab's 70 matched bodies: 0.26 / 0.21 / 0.20 at R = 2 / 3 / 4 mm; 90th percentile of |ln ratio|
# 0.56 / 0.52 / 0.34 (/tmp/p2/mass/RESULT.md).
# usage: python -B reviews/P2_reply_dismissed.py > /tmp/p2/reply_dismissed.txt
import sys, math, io, contextlib
sys.argv = ['x', 'none']
sys.path.insert(0, '/lab/reviews')
with contextlib.redirect_stdout(io.StringIO()):
    import P2_mass_th as T
SITES = {'w38 CC  (registered rule)': (38, 'CC', (1850, 2889), (1981, 2761)),
         'w38 MLO (registered rule)': (38, 'MLO', (2301, 2671), (2397, 2647)),
         'w30 CC  (stable)': (30, 'CC', (1345, 845), (1460, 852)),
         'w25 CC  (registered rule)': (25, 'CC', (2100, 1234), (2443, 1381))}
SPREAD = {2.0: 0.26, 3.0: 0.21, 4.0: 0.20}
for nm, (w, v, rc, pc) in SITES.items():
    for R in (2.0, 3.0, 4.0):
        a = T.th_at(w, v, 'recent', rc[0], rc[1], 'L', R); b = T.th_at(w, v, 'prior', pc[0], pc[1], 'L', R)
        print('%s | R %.0f mm | recent %.3g prior %.3g | ln ratio %+.2f | in benign spreads %+.1f' % (nm, R, a, b, math.log(a/b), math.log(a/b)/SPREAD[R]))
