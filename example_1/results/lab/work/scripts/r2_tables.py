# r2_tables.py <grtag> <prior|shape> [particles.py path] : writes into operators/r2/particles.py the tables estimated on the grain cache gr_<grtag>:
#   prior: B_PRIOR from work/r2/k6_prior_b_<grtag>.json (k21_front.py);  shape: G_SHAPE from work/r2/k21_G_<grtag>.json (k21_shape.py).
# The tables are literals in the operator (it reads no file); this script is the only writer, so every entry traces to the two estimators.
import sys, json, re
tag, what = sys.argv[1:3]; path = sys.argv[3] if len(sys.argv) > 3 else 'operators/r2/particles.py'
s = open(path).read()
if what == 'prior':
    P = json.load(open(f'work/r2/k6_prior_b_{tag}.json')); rows = []
    for k in range(4):
        rows.append(', '.join('(%d, %d): (%.3f, %.3f)' % (k, j, *P[f'{k},{j}']) for j in range(3)))
    lit = 'B_PRIOR = {' + ',\n           '.join(rows) + '}   # (octave, length): b0, tau from the 76 priors (k21_front.py %s)' % tag
    s, n = re.subn(r'(?ms)^B_PRIOR = \{.*?\}[^\n]*$', lit, s, count=1)
else:
    G = json.load(open(f'work/r2/k21_G_{tag}.json')); rows = []
    for c, v in G.items():
        t = ['%.3f' % x for x in v]; lines = [', '.join(t[i:i+16]) for i in range(0, len(t), 16)]
        rows.append('(%s): (%s)' % (c.replace(',', ', '), (',\n' + ' '*19).join(lines)))
    lit = 'G_SHAPE = {' + ',\n           '.join(rows) + '}   # k21_shape.py %s' % tag
    s, n = re.subn(r'(?ms)^G_SHAPE = \{.*?\}[^\n]*$', lit, s, count=1)
assert n == 1; open(path, 'w').write(s); print('written', what, 'from', tag, 'into', path)
