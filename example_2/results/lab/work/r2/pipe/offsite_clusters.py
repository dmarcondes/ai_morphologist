"""C11: are the answers that fall on no site of the layout the same physical places seen from several frames?
The layout holds only places that were boxed at least once, so an object never boxed cannot be a 'site'. Answers on
no site (registered frames) are mapped to the session map and clustered (single linkage, 0.5 AT sizes). For each
cluster with answers from >= 2 frames: how many frames answer it, and in how many registered frames the place is in view.
  python3 work/r2/pipe/offsite_clusters.py NAME -> work/r2/tables/offsite_NAME.txt"""
import sys, numpy as np
sys.path.insert(0, 'work/r2/layout'); import layout_tools as lt
name = sys.argv[1]; rows = [l.rstrip('\n').split('\t') for l in open('work/r2/tables/account_%s_answers.tsv' % name)]; hd = rows[0]; rows = rows[1:]
out = []
def pr(s): print(s); out.append(s)
b = [r for r in rows if r[hd.index('category')] == 'b_no_site']; tot_cl = 0; tot_in = 0
for sess in ('morning', 'noon', 'afternoon'):
    R = [r for r in b if r[hd.index('sess')] == sess]
    if not R: continue
    P = np.array([lt.to_map(r[0], [[float(r[2]), float(r[3])]])[0] for r in R]); n = len(R); lab = np.arange(n)
    for i in range(n):
        for j in range(i):
            if np.hypot(*(P[i] - P[j])) < 0.5: lab[lab == lab[i]] = lab[j]
    fr = lt.frames_of_session(sess, True)
    for c in np.unique(lab):
        m = lab == c; fs = sorted(set(R[i][0] for i in np.nonzero(m)[0]))
        if len(fs) < 2: continue
        ctr = P[m].mean(0); view = 0
        for f in fr:
            y, x = lt.from_map(f, [ctr])[0]
            if 0 <= y < 512 and 0 <= x < 640: view += 1
        d = [float(R[i][hd.index('dist_at')]) for i in np.nonzero(m)[0]]; sc = [float(R[i][hd.index('score')]) for i in np.nonzero(m)[0]]
        tot_cl += 1; tot_in += int(m.sum())
        pr('%s: one place answered in %d frames (%s), in view in %d registered frames; %.1f AT sizes from the nearest site (%s); scores %.1f to %.1f'
           % (sess, len(fs), ' '.join(fs), view, np.median(d), R[np.nonzero(m)[0][0]][hd.index('nearest_label')], min(sc), max(sc)))
pr('answers on no site: %d; in %d repeated places: %d; single answers: %d' % (len(b), tot_cl, tot_in, len(b) - tot_in))
open('work/r2/tables/offsite_%s.txt' % name, 'w').write('\n'.join(out) + '\n')
