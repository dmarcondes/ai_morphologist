"""Table: fold constants (params_heldout_<S>.json) next to the all-frames PARAMS of lab/operators/final/model.py; and the
held-out triples of the delivered operator from lab_heldout_<S>/errors.csv.   python3 -B table.py"""
import os, sys, json, csv, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'lab'))
sp = importlib.util.spec_from_file_location('delivered', os.path.join(LAB, 'operators/final/model.py')); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M); P = M.PARAMS
SE = ['morning', 'noon', 'afternoon']; J = {s: json.load(open(os.path.join(HERE, 'params_heldout_%s.json' % s))) for s in SE}
def rows(d, p=''):
    for k, v in d.items():
        if isinstance(v, dict): yield from rows(v, p + k + '.')
        else: yield p + k, v
def get(D, key):
    for k in key.split('.'): D = D[k]
    return D
def fmt(v):
    if isinstance(v, (list, tuple)): return '(' + ', '.join(fmt(x) for x in v) + ')'
    return '%.4g' % v
print('| constant | all frames (PARAMS) | ' + ' | '.join('held out %s' % s for s in SE) + ' |'); print('|---' * 5 + '|')
for k, _ in rows(J['morning']): print('| %s | %s | %s |' % (k, fmt(get(P, k)), ' | '.join(fmt(get(J[s], k)) for s in SE)))
tot = [0, 0, 0]
for s in SE:
    f = os.path.join(HERE, 'lab_heldout_%s' % s, 'errors.csv')
    if not os.path.exists(f): continue
    t = [0, 0, 0]
    for r in csv.DictReader(open(f)):
        if r['tod'] == s: t = [t[0] + int(r['ap_missed']), t[1] + int(r['at_missed']), t[2] + int(r['false'])]
    tot = [a + b for a, b in zip(tot, t)]; print('delivered operator, held out %s: %d/%d/%d' % (s, *t))
print('total: %d/%d/%d (%d)' % (*tot, sum(tot)))
