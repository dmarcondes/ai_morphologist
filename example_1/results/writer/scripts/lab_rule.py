"""The registered rule "it was there" as it was applied in a saved run: every group that reached the rule, read from the LOG the
operator wrote (internals.pkl of each woman; nothing is recomputed).

    python3 -B scripts/lab_rule.py [runs_dir] [out_txt]      defaults: work/runs/lab  work/lab_rule.txt

A group reached the rule when its LOG entry holds the values of the test (k, n_old, pe, n_new, n_gone, pc). Printed: the groups,
whether each was dismissed, and the counts: groups at the rule; dismissed; with pe <= 0.01; with pe <= 0.01 and pc <= 1/2 (the
groups that the count of new against lost objects keeps). Works on the lab's run and on the writer's (same LOG layout)."""
import sys, os, glob, pickle
runs = sys.argv[1] if len(sys.argv) > 1 else 'work/runs/lab'
out = sys.argv[2] if len(sys.argv) > 2 else 'work/lab_rule.txt'
ALPHA_E = 0.01
lines = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); lines.append(s)
P(f'lab_rule: runs = {runs}')
P('woman image          cy     cx  score   k n_old        pe n_new n_gone     pc  dismissed')
n = nd = npe = nkept = 0
for f in sorted(glob.glob(os.path.join(runs, 'w*', 'internals.pkl'))):
    w = os.path.basename(os.path.dirname(f)); L = pickle.load(open(f, 'rb'))['LOG']
    for name in ('CC_recent', 'MLO_recent'):
        for g in L.get(name, {}).get('groups', []):
            t = g[4]
            if not t or 'pe' not in t: continue
            n += 1; nd += bool(g[3]); npe += t['pe'] <= ALPHA_E; kept = t['pe'] <= ALPHA_E and t['pc'] <= 0.5; nkept += kept
            P(f'{w} {name:10s} {g[0]:7.0f} {g[1]:6.0f} {g[2]:6.2f} {t["k"]:3d} {t["n_old"]:5d} {t["pe"]:9.3g} {t["n_new"]:5d} '
              f'{t["n_gone"]:6d} {t["pc"]:6.3f}  {"yes" if g[3] else "no"}{"   (pe <= 0.01, kept by pc)" if kept else ""}')
P(f'groups at the rule: {n}; dismissed: {nd}; with pe <= {ALPHA_E}: {npe}; with pe <= {ALPHA_E} and pc <= 1/2 (kept by the count): {nkept}')
open(out, 'w').write('\n'.join(lines)+'\n')
