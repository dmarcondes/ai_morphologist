"""Answers on no site of the layout (category b of the account), grouped by place on the ground: the answers of a session
are projected to the session map (AT units) and linked when closer than 0.5 AT size. A place answered in several frames
is an object on the ground, not a chance response.  python3 work/r3/final/offsite.py ACCOUNT_PREFIX -> ACCOUNT_PREFIX_offsite.txt"""
import sys, csv, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab, labels
lt = labels.layout('r3'); pre = sys.argv[1]; rows = [r for r in csv.DictReader(open(pre + '_answers.tsv'), delimiter='\t') if r['category'] == 'b_no_site']
out = []; tot = {}
for s in lab.SE:
    rs = [r for r in rows if r['sess'] == s]
    if not rs: continue
    xy = np.array([lt.to_map(r['frame'], [[float(r['y']), float(r['x'])]])[0] for r in rs]); n = len(rs)
    d = np.hypot(xy[:, 0][:, None] - xy[:, 0][None], xy[:, 1][:, None] - xy[:, 1][None]) < 0.5; lab_ = -np.ones(n, int); k = 0
    for i in range(n):
        if lab_[i] >= 0: continue
        st = [i]; lab_[i] = k
        while st:
            u = st.pop()
            for v in np.nonzero(d[u] & (lab_ < 0))[0]: lab_[v] = k; st.append(v)
        k += 1
    for c in range(k):
        m = np.nonzero(lab_ == c)[0]; fr = sorted(set(rs[i]['frame'] for i in m)); key = '1 frame' if len(fr) == 1 else ('2-3 frames' if len(fr) <= 3 else '4 or more frames'); tot.setdefault(key, [0, 0]); tot[key][0] += 1; tot[key][1] += len(m)
        if len(fr) >= 2: out.append('  %s place at map (%.1f, %.1f): %d answers in %d frames (%s); nearest site %s at %.1f AT; scores %s' % (s, xy[m, 0].mean(), xy[m, 1].mean(), len(m), len(fr), ' '.join(fr), rs[m[0]]['nearest_label'], float(rs[m[0]]['dist_at']), ' '.join('%.1f' % float(rs[i]['score']) for i in m)))
head = ['answers on no site of the layout: %d' % len(rows)] + ['  places answered in %s: %d places, %d answers' % (k, v[0], v[1]) for k, v in sorted(tot.items())]
print('\n'.join(head + out)); open(pre + '_offsite.txt', 'w').write('\n'.join(head + out) + '\n')
