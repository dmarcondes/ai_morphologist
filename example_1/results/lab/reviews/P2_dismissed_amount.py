# Reviewer P, round 2. The fixed-window amount (white top-hat of ln(raw+1) by a disc of radius R+0.3 mm, summed over a disc of radius R;
# same code as P2_mass_th.py) then and now at a group that the lab's registered rule dismissed RIGHTLY: w25 CC (2100,1234), whose
# prior counterpart is the group the operator itself answers on the prior at (2443,1381) (matched by eye through the large oval body,
# recent (1805,1015) -> prior (2190,1185); crops D_w25_* of P2_figs.sh).  Benign spread of the ln ratio over the lab's 70 matched
# bodies: 0.26 / 0.21 / 0.20 at R = 2 / 3 / 4 mm (/tmp/p2/mass/RESULT.md).
# usage: python -B reviews/P2_dismissed_amount.py
import sys, math, io, contextlib
sys.argv = ['x', 'none']
sys.path.insert(0, '/lab/reviews')
with contextlib.redirect_stdout(io.StringIO()):
    import P2_mass_th as T
SITES = {'w25 CC group dismissed by the registered rule (outside targets)': (25, 'CC', (2100, 1234), (2443, 1381))}
SPREAD = {2.0: 0.26, 3.0: 0.21, 4.0: 0.20}
for nm, (w, v, rc, pc) in SITES.items():
    for R in (2.0, 3.0, 4.0):
        a = T.th_at(w, v, 'recent', rc[0], rc[1], 'L', R); b = T.th_at(w, v, 'prior', pc[0], pc[1], 'L', R)
        print('%s | R %.0f mm | recent %.3g prior %.3g | ln ratio %+.2f | in benign spreads %+.1f' % (nm, R, a, b, math.log(a/b), math.log(a/b)/SPREAD[R]))
