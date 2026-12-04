"""th2 diagnostic (evaluation only): thermal group evidence of target objects vs non-mine objects, per session, per run.
usage: python3 work/r2/stats/th2_evid.py RUN [RUN ...]"""
import sys, pickle, numpy as np
def sess(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
for run in sys.argv[1:]:
    D = pickle.load(open('work/r2/runs/%s/fit.pkl' % run, 'rb')); res = D['res']; lab = D['lab']; out = []
    for s in ['morning', 'noon', 'afternoon']:
        fs = [f for f in res if sess(f) == s]
        ut = np.concatenate([res[f]['U'][lab[f] == 2, 1] for f in fs]); un = np.concatenate([res[f]['U'][lab[f] == 0, 1] for f in fs])
        uv = np.concatenate([res[f]['U'][lab[f] == 2, 0] for f in fs])
        out.append('%s: targets n=%d u_T median %.2f, P(u_T>3) %.2f, P(u_T=0) %.2f | non-mine objects P(u_T>3) %.3f' % (s[:4], len(ut), np.median(ut), (ut > 3).mean(), (ut == 0).mean(), (un > 3).mean()))
    print('%-8s ' % run + ' ; '.join(out))
