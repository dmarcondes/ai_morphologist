"""What the rules of time do on the training data: the back end of the operator replayed with the prior exam ignored.

    python3 -B scripts/m_notime.py [operator_dir] [runs_dir] [out_dir] [out_txt]

Uses replay.py: the saved tables of the full run (objects, scores, single-image groups) are passed again through
operator.run, with operator.answer forced to time=False. In that mode the operator reads no prior image: no registration,
no "was there" rule, no rule of the frame, no new body. Groups, the pair rule and the drawing are unchanged. The outputs are
evaluated by evaluate.py and compared, region by region, with the run itself. Nothing is fitted or chosen here."""
import sys, os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.append(HERE)
import replay, evaluate

opdir = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(W, 'operator'))
runs = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(W, 'work/runs/final'))
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else os.path.join(W, 'work/runs/v_notime'))
txt = sys.argv[4] if len(sys.argv) > 4 else os.path.join(W, 'work/m_notime.txt')

import glob, pickle
op = replay.load_operator(opdir)
orig = op.answer
op.answer = lambda res, px, vr, key, rnd, time=True: orig(res, px, vr, key, rnd, time=False)
women = sorted(os.path.basename(d) for d in glob.glob(os.path.join(runs, 'w*')))
for w in women:
    z = pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))
    replay.replay(op, z, w, out)

lines = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); lines.append(s)
P('m_notime: operator', opdir, ' runs', runs, ' prior exam ignored ->', out)
for name, d in (('run as delivered', runs), ('prior exam ignored', out)):
    r = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'evaluate.py'), d], capture_output=True, text=True)
    P('---', name); P(r.stdout.strip())
open(txt, 'w').write('\n'.join(lines)+'\n')
