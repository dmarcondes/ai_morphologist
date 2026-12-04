# Reviewer M, round 1. oct5_women.py <operator_dir> <out.json> w.. : harness.one() (with --detect) on the listed women only;
# writes {'women': {w: per-image dict as in the harness json}} (no summary: counts need all 38 women).
import sys, json
opdir, outp, women = sys.argv[1], sys.argv[2], sys.argv[3:]
sys.argv = ['harness.py', opdir, outp, '--detect', '--procs', '1']
sys.path.insert(0, '/lab/reviews/M1')
import harness
R = {}
for w in women:
    R[w] = harness.one(w)[1]; print(w, flush=True)
json.dump(dict(women=R), open(outp, 'w'))
