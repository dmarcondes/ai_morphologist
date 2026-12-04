"""Reviewer E, sensitivity study: table of the results in /tmp/reviewE/sens/res/*.json (printed as markdown)."""
import json, os, collections

D = '/tmp/reviewE/sens/res'
ORDER = ['baseline', 'DELTA_COARSE_0', 'DELTA_COARSE_2.77', 'DELTA_COARSE_3.00', 'DELTA_COARSE_3.72', 'DELTA_COARSE_3.81',
         'T0_3.5', 'T0_4.5', 'D_ZONE_5', 'D_ZONE_7', 'RLOC_15', 'RLOC_25', 'TOL_T_10', 'TOL_T_20', 'TOL_V_15', 'TOL_V_25',
         'SUP_12', 'SUP_18', 'CLEAR_8', 'CLEAR_12', 'RHO_0.75', 'RHO_1.5', 'SD_S_3.0', 'SD_S_5.0', 'E_0.25_0.75',
         'E_0.75_0.25', 'H0_2.0', 'H0_3.0', 'W_SE_7']
B = json.load(open(f'{D}/baseline.json'))


def ms(lst):
    c = collections.Counter(lst)
    return ', '.join(f'{k}' + (f' ×{v}' if v > 1 else '') for k, v in sorted(c.items())) or '–'


def diff(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    plus = ca-cb; minus = cb-ca
    return ms(list(plus.elements())), ms(list(minus.elements()))


rows = []; details = []; checks = []
for n in ORDER:
    if not os.path.exists(f'{D}/{n}.json'): continue
    R = json.load(open(f'{D}/{n}.json')); t = R['totals']; W = R['women']
    flips = []
    for w in sorted(W):
        a, b = W[w], B['women'][w]
        if a['diag'] != b['diag']:
            flips.append(f"{w} {'diagnosed' if a['diag'] else 'undiagnosed'} ({'has' if a['has'] else 'no'} target)")
    miss = [m for w in W for m in W[w]['missed']]; fal = [f for w in W for f in W[w]['false']]
    bmiss = [m for w in B['women'] for m in B['women'][w]['missed']]; bfal = [f for w in B['women'] for f in B['women'][w]['false']]
    val = ', '.join(f'{k}={v:g}' for k, v in R['pert'].items()) or ('as delivered' if n == 'baseline' else n.replace('_', '=', 1) if n.startswith('H0') else 'W_SE=' + n.split('_')[-1] + ' (new grains)')
    if n.startswith('H0'): val += ' (new grains)'
    rows.append(f"| {n} | {val} | {t['missed']} | {t['false']} | {t['women_missed']} | {t['women_false']} | "
                f"{'; '.join(flips) or '–'} | {t['prior_regions']} ({t['prior_women']} women) |")
    if n == 'baseline':
        details.append(f'**baseline** missed: {ms(miss)}. False: {ms(fal)}.')
    else:
        mp, mm = diff(miss, bmiss); fp, fm = diff(fal, bfal)
        details.append(f'**{n}**: missed +[{mp}] −[{mm}]; false +[{fp}] −[{fm}]')
    c, cb = R['counters'], B['counters']
    ch = [k for k in c if abs(float(c[k])-float(cb[k])) > 1e-9]
    checks.append(f"| {n} | {', '.join(ch) or 'NONE'} | {R['state'] if n == 'baseline' else {k: v for k, v in R['state'].items() if v != B['state'][k]}} |")

print('| run | constant | missed | false | women missed | women false | women that flip vs baseline | regions on prior images |')
print('|---|---|---|---|---|---|---|---|')
print('\n'.join(rows))
print('\n### Missed / false regions vs baseline (woman image; + = new, − = gone)\n')
print('\n\n'.join(details))
print('\n### Verification that each perturbation acts (pipeline fingerprints that differ from baseline; patched state)\n')
print('| run | fingerprints changed | state changed |\n|---|---|---|')
print('\n'.join(checks))
