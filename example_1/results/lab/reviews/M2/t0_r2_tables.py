# Reviewer M2 (T0 task): copy of work/scripts/r2_tables.py. Usage: t0_r2_tables.py <in.json> <prior|shape> <particles.py path> <label>.
# Changes: reads the JSON given (scratch) instead of work/r2/<...>_<grtag>.json; path is mandatory (an operator copy in /tmp/M2/t0);
# the comment after the table names <label> instead of the grtag. The literal is formatted exactly as by the lab's script.
# prior: a cell that k21_front cannot estimate at this T0 (fewer than 10 prior images with N >= 30 above T0) is allowed ONLY in octaves 2-3,
# whose scores the operator discards (particles.objects, COARSE = 'body': S = -inf for octaves >= 2); it keeps the lab's T0 = 4 value
# (work/r2/k6_prior_b_x1.json) only so that particles.score can be evaluated; it changes no output. Listed on stdout.
# r2_tables.py <grtag> <prior|shape> [particles.py path] : writes into operators/r2/particles.py the tables estimated on the grain cache gr_<grtag>:
#   prior: B_PRIOR from work/r2/k6_prior_b_<grtag>.json (k21_front.py);  shape: G_SHAPE from work/r2/k21_G_<grtag>.json (k21_shape.py).
# The tables are literals in the operator (it reads no file); this script is the only writer, so every entry traces to the two estimators.
import sys, json, re
src, what, path, tag = sys.argv[1:5]
assert path.startswith('/tmp/M2/t0/')
s = open(path).read()
if what == 'prior':
    P = json.load(open(src)); rows = []
    P4 = json.load(open('work/r2/k6_prior_b_x1.json'))
    for k in range(4):
        for j in range(3):
            if f'{k},{j}' not in P:
                assert k >= 2, f'cell {k},{j} of a scoring octave not estimated'
                P[f'{k},{j}'] = P4[f'{k},{j}']; print(f'  cell ({k}, {j}) not estimable at this T0: T0 = 4 value kept (octave {k}: no score uses it)')
    for k in range(4):
        rows.append(', '.join('(%d, %d): (%.3f, %.3f)' % (k, j, *P[f'{k},{j}']) for j in range(3)))
    lit = 'B_PRIOR = {' + ',\n           '.join(rows) + '}   # (octave, length): b0, tau from the 76 priors (k21_front.py %s)' % tag
    s, n = re.subn(r'(?ms)^B_PRIOR = \{.*?\}[^\n]*$', lit, s, count=1)
else:
    G = json.load(open(src)); rows = []
    for c, v in G.items():
        t = ['%.3f' % x for x in v]; lines = [', '.join(t[i:i+16]) for i in range(0, len(t), 16)]
        rows.append('(%s): (%s)' % (c.replace(',', ', '), (',\n' + ' '*19).join(lines)))
    lit = 'G_SHAPE = {' + ',\n           '.join(rows) + '}   # k21_shape.py %s' % tag
    s, n = re.subn(r'(?ms)^G_SHAPE = \{.*?\}[^\n]*$', lit, s, count=1)
assert n == 1; open(path, 'w').write(s); print('written', what, 'from', tag, 'into', path)
