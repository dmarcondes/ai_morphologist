"""One session left out, for the writer's operator: the constants of kind E are replaced by the lab's estimates on the other
two sessions (writer/work/loso/params_heldout_<session>.json, produced from the lab's chain by a helper; README there), the
operator is run on all frames (s10) and the errors of the held-out session are summed. The constant c is kept at 2.83: its
definition uses no target, and the fold values of the lab (3.28, 3.67, 3.51) are those of another operator.
usage: s37_loso.py <operator dir> ; writes writer/work/loso/writer_heldout.txt"""
import json, os, sys, subprocess, csv
import numpy as np
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); op = sys.argv[1]; tot = np.zeros(3, int); ins = np.zeros(3, int); L = []
base = {r['frame']: r for r in csv.DictReader(open(os.path.join(root, 'writer/work/ev_writer/errors.csv')))}
for s in ('morning', 'noon', 'afternoon'):
    ov = json.load(open(os.path.join(root, 'writer/work/loso/params_heldout_%s.json' % s))); ov['unit_c'] = 2.83; out = os.path.join(root, 'writer/work/loso/writer_heldout_' + s)
    subprocess.run([sys.executable, os.path.join(root, 'writer/scripts/s10_eval.py'), op, out, json.dumps(ov)], check=True, stdout=subprocess.DEVNULL)
    R = [r for r in csv.DictReader(open(os.path.join(out, 'errors.csv'))) if r['tod'] == s]; e = np.array([[int(r[k]) for k in ('ap_missed', 'at_missed', 'false')] for r in R]).sum(0)
    b = np.array([[int(base[r['frame']][k]) for k in ('ap_missed', 'at_missed', 'false')] for r in R]).sum(0); tot += e; ins += b
    L.append('held out %-9s: %d | %d | %d   (constants of all three sessions: %d | %d | %d)' % (s, *e, *b))
L.append('all three held out: %d | %d | %d   (constants of all three sessions: %d | %d | %d)' % (*tot, *ins))
open(os.path.join(root, 'writer/work/loso/writer_heldout.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
