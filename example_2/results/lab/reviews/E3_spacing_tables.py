"""E3 spacing: per-frame markdown table of task 1 from /tmp/revE3/spacing/dev_final.pkl (E3_spacing_verify.py).
  python3 reviews/E3_spacing_tables.py"""
import pickle
D = pickle.load(open('/tmp/revE3/spacing/dev_final.pkl', 'rb'))
print('| frame | session | anchors | main | n | cv | d0 | h | P1 |'); print('|---|---|---|---|---|---|---|---|---|')
for f, s, na, m, n, cv, d0, h, p1 in D['rows']:
    print('| %s | %s | %d | %s | %s | %s | %s | %s | %s |' % (f, s[:4], na, 'y' if m else '-', n if m else '', '%.3f' % cv if m else '', '%.1f' % d0 if m else '', '%.1f' % h if m else '', '%.3f' % p1 if m else ''))
