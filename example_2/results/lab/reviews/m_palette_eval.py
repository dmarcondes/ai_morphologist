"""Reviewer M, palette step 4 evaluation: errors and recall by class x session of /tmp/revM/pred_*.npz; status changes
of targets between runs. Output: /tmp/revM/palette_eval.txt   usage: python3 reviews/m_palette_eval.py"""
import sys, json, glob, os, numpy as np
sys.path.insert(0, 'work/lib'); import evalmines
NAMES = ['base', 'tgrey', 'linet', 'tgrey_linet']; SES = ['morning', 'noon', 'afternoon']; CL = ['at_plastic', 'at_metal', 'ap_plastic', 'ap_metal']
fids = sorted(os.path.basename(p) for p in glob.glob('data/f*'))
GT = {f: (np.load('data/%s/frame_target.npz' % f, allow_pickle=True), json.load(open('data/%s/frame.json' % f))['time_of_day']) for f in fids}
out = []; found = {}
for n in NAMES:
    p = '/tmp/revM/pred_%s.npz' % n
    if not os.path.exists(p): out.append('%s: missing' % n); continue
    D = np.load(p); tot = dict(ap_miss=0, at_miss=0, fa=0); by = {s: dict(ap_miss=0, at_miss=0, fa=0) for s in SES}; F = []
    for f in fids:
        t, s = GT[f]; c = evalmines.count(D[f][:, :3], 0.0, t['boxes'], t['classes'])
        for k in tot: tot[k] += c[k]; by[s][k] += c[k]
        F += [(f, j, s, str(cl), bool(c['taken'][j])) for j, cl in enumerate(t['classes'])]
    found[n] = F
    out.append('%-12s total: AP missed %d, AT missed %d, false alarms %d (sum %d) | ' % (n, tot['ap_miss'], tot['at_miss'], tot['fa'], sum(tot.values())) +
               ' | '.join('%s %d/%d/%d' % (s, by[s]['ap_miss'], by[s]['at_miss'], by[s]['fa']) for s in SES))
    out.append('   recall found/total: ' + '; '.join('%s: ' % s + ', '.join('%s %d/%d' % (c, sum(x[4] for x in F if x[2] == s and x[3] == c), sum(1 for x in F if x[2] == s and x[3] == c)) for c in CL) for s in SES))
out.append('\nstatus changes vs base (found->missed / missed->found), by session x class')
for n in NAMES[1:]:
    if n not in found or 'base' not in found: continue
    A = found['base']; B = found[n]; out.append(' %s vs base:' % n)
    for s in SES:
        out.append('   %-9s ' % s + ', '.join('%s %d/%d' % (c, sum(1 for a, b in zip(A, B) if a[2] == s and a[3] == c and a[4] and not b[4]), sum(1 for a, b in zip(A, B) if a[2] == s and a[3] == c and not a[4] and b[4])) for c in CL))
if 'tgrey' in found and 'linet' in found:
    A = found['tgrey']; B = found['linet']; out.append(' linet vs tgrey:')
    for s in SES:
        out.append('   %-9s ' % s + ', '.join('%s %d/%d' % (c, sum(1 for a, b in zip(A, B) if a[2] == s and a[3] == c and a[4] and not b[4]), sum(1 for a, b in zip(A, B) if a[2] == s and a[3] == c and not a[4] and b[4])) for c in CL))
open('/tmp/revM/palette_eval.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
