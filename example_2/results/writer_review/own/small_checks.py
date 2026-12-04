import sys, os, csv, numpy as np
sys.dont_write_bytecode = True
R = '/lab_writer'
sys.path.insert(0, R + '/writer/scripts/lib')
from common import *
rows = list(csv.DictReader(open(R + '/organiser_run/errors_by_frame.csv')))
t = np.array([float(r['time_s']) for r in rows]); m = np.array([float(r['peak_memory_mb']) for r in rows])
print('organiser: time median %.1f max %.1f s; memory median %.0f max %.0f MB' % (np.median(t), t.max(), np.median(m), m.max()))
print('frames with no answer:', [r['frame'] for r in rows if int(r['answer_points']) == 0])
for name, base in (('writer(organiser run)', R + '/organiser_run/outputs'), ('lab final (round_3)', R + '/lab/organiser_runs/round_3/outputs')):
    fd = []; big = [0, 0]; hsb = {}; tot = np.zeros(3, int)
    for f in FRAMES:
        o = np.load(os.path.join(base, f + '.npz')); b, c = targets(f); mm = o['mines']; ans = mm[mm[:, 2] >= float(o['threshold'])]
        found, used, _ = match(b, ans); tot += errors(b, c, mm, float(o['threshold']))
        fp = ans[~used]; fd += list(np.minimum(np.minimum(fp[:, 0], fp[:, 1]), np.minimum(511 - fp[:, 0], 639 - fp[:, 1])))
        hs = 0.25 * ((b[:, 2] - b[:, 0] + 1) + (b[:, 3] - b[:, 1] + 1))
        for lo, hi in ((0, 2.5), (2.5, 4), (4, 6), (6, 9), (9, 14), (14, 20), (20, 25), (25, 29.1), (29.1, 99)):
            s = (hs >= lo) & (hs < hi); k = hsb.setdefault((lo, hi), [0, 0]); k[0] += int(found[s].sum()); k[1] += int(s.sum())
    fd = np.array(fd)
    print(name, 'errors', tot, '| false points with db<=1: %d, 1<db<8: %d, 8-30: %d, >=30: %d (area shares: %.3f %.3f %.3f)' % ((fd <= 1).sum(), ((fd > 1) & (fd < 8)).sum(), ((fd >= 8) & (fd < 30)).sum(), (fd >= 30).sum(),
        1 - (508 * 636) / (512 * 640), (508 * 636 - 496 * 624) / (512 * 640), (496 * 624 - 452 * 580) / (512 * 640)))
    print('   found by half-size:', '  '.join('%s-%s: %d/%d' % (lo, hi, a, n) for (lo, hi), (a, n) in hsb.items()))
