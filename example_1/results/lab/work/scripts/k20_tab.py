# k20_tab.py tag1 tag2 ... : table of the K20 front-end sweep from work/r2/sweep/eval_<tag>.txt (r2_eval.py output against
# work/final_out) and work/r2/out_<tag>/<w>.pkl. Prints the markdown table and, per config, the +/- lines on recent images.
# Woman-level decision = the woman has at least one answer region (score >= region_threshold) on CC_recent or MLO_recent
# (the decision used by evalreg.evaluate for women missed / false women); "changed" = differs from work/final_out.
import sys, pickle
WOMEN = [f'w{i:02d}' for i in range(1, 39)]
def decision(d):
    out = {}
    for w in WOMEN:
        R = pickle.load(open(f'{d}/{w}.pkl', 'rb'))
        out[w] = any(r[2] >= R[im]['region_threshold'] for im in ('CC_recent', 'MLO_recent') for r in R[im]['regs'])
    return out
D0 = decision('work/final_out')
rows = []; details = []
for tag in sys.argv[1:]:
    L = open(f'work/r2/sweep/eval_{tag}.txt').read().splitlines()
    counts = L[0]; strokes = next(l for l in L if l.startswith('strokes found'))
    diff = [l.strip() for l in L if l.startswith('  + ') or l.startswith('  - ')]
    rec = [l for l in diff if '_recent' in l]
    add = sum(l.startswith('+') for l in rec); rem = sum(l.startswith('-') for l in rec)
    npri = len(diff)-len(rec)
    D = decision(f'work/r2/out_{tag}')
    ch = [f"{w}({'+' if D[w] else '-'})" for w in WOMEN if D[w] != D0[w]]
    rows.append(f"| {tag} | {counts} | {strokes.replace('strokes found by diameter (mm) ', '').replace(' | ', '; ')} | +{add} / -{rem} (priors: {npri}) | {' '.join(ch) or 'none'} |")
    details.append((tag, rec))
print('| config | missed / false / women missed / false women / regions on priors | strokes found by diameter (mm), answers on/away from paint | recent regions differing from baseline (added / removed) | woman-level decision changed |')
print('|---|---|---|---|---|')
print('\n'.join(rows))
print()
for tag, rec in details:
    print(f'**{tag}**: ' + ('none' if not rec else ''))
    if rec:
        print('```'); print('\n'.join(rec)); print('```')
    print()
