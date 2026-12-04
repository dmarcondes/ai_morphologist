"""Where two runs of s10 differ with respect to the frame border: boxes touching the border (within 2 px) found / not found,
other boxes, and answer points that found no mine by distance to the border. usage: s13_border_account.py <run A> <run B>"""
import numpy as np, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
for run in sys.argv[1:3]:
    bf = bt = of = ot = 0; fd = []
    for f in FRAMES:
        o = np.load(os.path.join(run, f + '.npz')); b, c = targets(f); m = o['mines']; ans = m[m[:, 2] >= float(o['threshold'])]; found, used, _ = match(b, ans)
        border = np.minimum(np.minimum(b[:, 0], b[:, 1]), np.minimum(511 - b[:, 2], 639 - b[:, 3])) <= 2
        bf += (found & border).sum(); bt += border.sum(); of += (found & ~border).sum(); ot += (~border).sum()
        fp = ans[~used]; fd += list(np.minimum(np.minimum(fp[:, 0], fp[:, 1]), np.minimum(511 - fp[:, 0], 639 - fp[:, 1])))
    fd = np.array(fd)
    print('%-28s border boxes found %d of %d | other boxes found %d of %d | false points: within 8 px of the border %d, 8-30 px %d, beyond %d' % (os.path.basename(run), bf, bt, of, ot, (fd < 8).sum(), ((fd >= 8) & (fd < 30)).sum(), (fd >= 30).sum()))
