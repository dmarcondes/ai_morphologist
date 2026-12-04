"""Tables for the vessel construction (Reviewer P round 2): regions.csv, distributions, trade-offs.
Writes /tmp/p2/vessel/regions.csv and /tmp/p2/vessel/analysis.md"""
import json, glob, csv, math
import numpy as np
import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/p2/vessel'
rows = []; imgs = []
for f in sorted(glob.glob(f'{OUT}/rows/*.json')):
    d = json.load(open(f)); imgs.append(d['image']); rows += d['rows']


def grp(r):
    if r['unit'] == 'target': return 'target'
    if r['kind'] == 'false': return 'vessel' if r['vessel_site'] else 'other_false'
    return r['kind']  # op_hit / prior


for r in rows: r['group'] = grp(r)
import os
NULL = json.load(open(f'{OUT}/null_discs.json')) if os.path.exists(f'{OUT}/null_discs.json') else {}
for r in rows:
    nd = NULL.get(f"{r['w']}_{r['im']}")
    r['pL_img'] = float(np.mean(np.array(nd['Lmax']) >= r['Lmax'])) if nd else float('nan')
    r['pLp_img'] = float(np.mean(np.array(nd['Lpair']) >= r['Lpair'])) if nd else float('nan')
cols = ['w', 'im', 'unit', 'label', 'group', 'kind', 'vessel_site', 'cy', 'cx', 'score', 'area_mm2', 'R_mm', 'Lmax', 'Lpair',
        'npaired_px', 'Lcont', 'beyond', 'ncomp', 'nmarks', 'f05', 'f15', 'Lon', 'pL_img', 'pLp_img', 'px']
with open(f'{OUT}/regions.csv', 'w', newline='') as fh:
    wr = csv.writer(fh); wr.writerow(cols)
    for r in sorted(rows, key=lambda r: (r['w'], r['im'], r['unit'], r['label'])):
        wr.writerow([(round(r[c], 3) if isinstance(r[c], float) else r[c]) for c in cols])

M = ['Lmax', 'Lpair', 'Lcont', 'beyond', 'Lon', 'f05', 'f15', 'pL_img', 'pLp_img']
G = ['vessel', 'target', 'other_false', 'op_hit', 'prior']
out = []
P = out.append
P(f'Units measured: ' + ', '.join(f'{g} {sum(r["group"] == g for r in rows)}' for g in G) + f'; images processed {len(imgs)}\n')
P('### Distributions (median [q25, q75], min-max; f05/f15 over units with >= 1 answered mark)\n')
P('| group | n | ' + ' | '.join(M) + ' |'); P('|' + '---|' * (len(M) + 2))
for g in G:
    rr = [r for r in rows if r['group'] == g]
    cells = []
    for m in M:
        v = np.array([r[m] for r in rr], float); v = v[~np.isnan(v)]
        cells.append('–' if v.size == 0 else f'{np.median(v):.2f} [{np.percentile(v, 25):.2f}, {np.percentile(v, 75):.2f}], {v.min():.2f}–{v.max():.2f}')
    P(f'| {g} | {len(rr)} | ' + ' | '.join(cells) + ' |')


def fmt(r):
    s = lambda x: '–' if (x is None or (isinstance(x, float) and math.isnan(x))) else (f'{x:.2f}' if isinstance(x, float) else str(x))
    return (f"| {r['w']} | {r['im']} | ({r['cy']:.0f},{r['cx']:.0f}) | {r['kind']} | {s(r['score'])} | {r['area_mm2']:.0f} | {r['Lmax']:.1f} | {r['Lpair']:.1f} | "
            f"{r['Lcont']:.1f} | {r['beyond']:.1f} | {r['Lon']:.1f} | {r['nmarks']} | {s(r['f05'])} | {s(r['f15'])} | {s(r['pL_img'])} | {s(r['pLp_img'])} |")


HDR = '| w | image | centroid | kind | score | area mm² | Lmax | Lpair | Lcont | beyond | Lon | marks | f05 | f15 | pL_img | pLp_img |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|'
for g, title in [('vessel', 'Vessel false regions (the 7 sites)'), ('other_false', 'Other false regions (recent)'),
                 ('target', 'Target regions (all components, sorted by Lmax)'), ('op_hit', 'Operator regions that found a target'),
                 ('prior', 'Answered regions on priors')]:
    P(f'\n### {title}\n'); P(HDR)
    for r in sorted([r for r in rows if r['group'] == g], key=lambda r: -r['Lmax']): P(fmt(r))

# trade-off
rules = []
for a in [2, 3, 5, 6, 7, 8, 10, 12]: rules.append((f'Lpair >= {a}', lambda r, a=a: r['Lpair'] >= a))
for b in [5, 8, 10, 12, 15, 18, 20]: rules.append((f'Lmax >= {b}', lambda r, b=b: r['Lmax'] >= b))
for b in [5, 8, 10, 12, 15]: rules.append((f'Lon >= {b} (line within 0.5 mm of a mark)', lambda r, b=b: r['Lon'] >= b))
for b in [5, 8, 12]:
    for c in [0.5, 0.75, 0.9]:
        rules.append((f'Lmax >= {b} and f05 >= {c}', lambda r, b=b, c=c: r['Lmax'] >= b and (r['f05'] >= c if not math.isnan(r['f05']) else False)))
for b in [8, 12]:
    for c in [0.75, 1.0]:
        rules.append((f'Lmax >= {b} and f15 >= {c}', lambda r, b=b, c=c: r['Lmax'] >= b and (r['f15'] >= c if not math.isnan(r['f15']) else False)))
for x, y in [(20, 0), (30, 0), (20, 3), (30, 5), (45, 5)]:
    rules.append((f'Lcont >= {x} and beyond >= {y}', lambda r, x=x, y=y: r['Lcont'] >= x and r['beyond'] >= y))
for a, b in [(5, 12), (5, 15), (6, 18)]:
    rules.append((f'Lpair >= {a} and Lmax >= {b}', lambda r, a=a, b=b: r['Lpair'] >= a and r['Lmax'] >= b))
n = {g: sum(r['group'] == g for r in rows) for g in G}
P('\n### Trade-off (counts of units the rule calls vascular)\n')
P(f'| rule | vessel caught /{n["vessel"]} | target regions hit /{n["target"]} | op regions on targets hit /{n["op_hit"]} | other false caught /{n["other_false"]} | prior regions caught /{n["prior"]} | targets hit (names) |')
P('|---|---|---|---|---|---|---|')
for name, f in rules:
    c = {g: [r for r in rows if r['group'] == g and f(r)] for g in G}
    names = ', '.join(f"{r['w']} {r['im'].split('_')[0]} ({r['cy']:.0f},{r['cx']:.0f})" for r in c['target'])
    P(f'| {name} | {len(c["vessel"])} | {len(c["target"])} | {len(c["op_hit"])} | {len(c["other_false"])} | {len(c["prior"])} | {names} |')

if NULL:
    a = np.concatenate([v['Lmax'] for v in NULL.values()]); b = np.concatenate([v['Lpair'] for v in NULL.values()])
    P(f'\n### Random discs (radius 6 mm = 4 mm region + 2 mm), 300 per recent image, n = {a.size}\n')
    P('- Lmax: median %.1f, q25 %.1f, q75 %.1f, q90 %.1f; P(Lmax>=5) %.2f, P(>=8) %.2f, P(>=12) %.2f, P(>=18) %.2f' % (np.median(a), *np.percentile(a, [25, 75, 90]), (a >= 5).mean(), (a >= 8).mean(), (a >= 12).mean(), (a >= 18).mean()))
    P('- Lpair: median %.1f, q75 %.1f, q90 %.1f; P(Lpair>=5) %.2f, P(>=8) %.2f, P(>=10) %.2f' % (np.median(b), *np.percentile(b, [75, 90]), (b >= 5).mean(), (b >= 8).mean(), (b >= 10).mean()))
P('\n### Image-level background (fraction of breast pixels; recent images)\n')
rec = [i for i in imgs if 'recent' in i['im']]
for k in ['thin_frac', 'L2', 'L5', 'L12', 'pair_frac', 'Lp5', 'Lmax_img']:
    v = np.array([i[k] for i in rec])
    P(f'- {k}: median {np.median(v):.4g}, q10 {np.percentile(v, 10):.4g}, q90 {np.percentile(v, 90):.4g}, max {v.max():.4g}')
P(f'- seconds per image: median {np.median([i["secs"] for i in imgs]):.0f}')
open(f'{OUT}/analysis.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[:12]))
