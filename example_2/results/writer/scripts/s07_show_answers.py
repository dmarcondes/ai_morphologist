"""Frames with the answer of a run overlaid: boxes (found white, missed red), answer points (hit: green +, false: yellow x for
objects the sensors answer, magenta x for objects admitted by the spacing law). usage: s07_show_answers.py <run dir> out.png f.. """
import numpy as np, pickle, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
run, out, fr = sys.argv[1], sys.argv[2], sys.argv[3:]
fig, ax = plt.subplots(len(fr), 2, figsize=(14, 5.6 * len(fr)), squeeze=False)
for i, f in enumerate(fr):
    u = load(f); d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); m = d['mines']; k = m[:, 2] >= 0; ans = m[k]; Ls = d['L_sensor'][k]
    found, used, tgt = match(u['boxes'], ans)
    for j, im in enumerate((u['rgb'], u['lwir'])):
        a = ax[i, j]; a.imshow(im); a.axis('off'); a.set_title('%s %s %s  t=%s d0=%s P1=%s err=%s' % (f, u['meta']['time_of_day'], 'rgb' if j == 0 else 'lwir', d['t'], None if d['d0'] is None else round(d['d0'], 1), None if d['p_pattern'] is None else round(d['p_pattern'], 2), d['err']), fontsize=9)
        for b, c, fd in zip(u['boxes'], u['classes'], found):
            a.add_patch(plt.Rectangle((b[1] - .5, b[0] - .5), b[3] - b[1] + 1, b[2] - b[0] + 1, fill=False, ec='white' if fd else 'red', lw=1.2, ls='-' if c.startswith('at') else '--'))
        for p, us, ls in zip(ans, used, Ls):
            if us: a.plot(p[1], p[0], '+', c='lime', ms=7)
            else: a.plot(p[1], p[0], 'x', c='yellow' if ls >= 0 else 'magenta', ms=9, mew=2); a.text(p[1] + 5, p[0], '%.1f' % p[2], color='yellow', fontsize=7)
plt.tight_layout(); plt.savefig(out, dpi=72)
