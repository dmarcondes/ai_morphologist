"""th2: rendering table from work/r2/tables/tests_<CFG>.tsv (last row per set) + per-frame times.
usage: python3 work/r2/stats/th2_render_table.py CFG [CFG ...]"""
import sys, csv, numpy as np
ROOT = '/lab'
SETS = ['dev', 'therm_arclen', 'therm_rank', 'therm_gauss', 'therm_sat30', 'therm_q16', 'therm_const']
REND = ['dev', 'therm_arclen', 'therm_rank', 'therm_gauss', 'therm_sat30', 'therm_q16']   # spread over renderings (therm_const: no thermal signal)
rows = {}
for c in sys.argv[1:]:
    last = {}
    for r in csv.DictReader(open('%s/work/r2/tables/tests_%s.tsv' % (ROOT, c)), delimiter='\t'): last[r['set']] = r
    rows[c] = last
print('AT missed (AP missed / answers on no box; equal-cost sum) per set')
print('| config | ' + ' | '.join(SETS) + ' | AT range over the 6 renderings (max-min) | AT sd | sum range |')
print('|---|' + '---|' * (len(SETS) + 3))
for c, last in rows.items():
    cells = []; at = []; sm = []
    for s in SETS:
        r = last.get(s)
        if r is None: cells.append('-'); continue
        a, b, f = int(r['ap_miss']), int(r['at_miss']), int(r['fa'])
        cells.append('**%d** (%d / %d; %d)' % (b, a, f, a + b + f))
        if s in REND: at.append(b); sm.append(a + b + f)
    rng = '%d (%d-%d)' % (max(at) - min(at), min(at), max(at)) if len(at) == len(REND) else '-'
    print('| %s | %s | %s | %s | %s |' % (c, ' | '.join(cells), rng, ('%.1f' % np.std(at)) if len(at) == len(REND) else '-',
                                        ('%d (%d-%d)' % (max(sm) - min(sm), min(sm), max(sm))) if len(sm) == len(REND) else '-'))
print('\nper session AT missed (morning / noon / afternoon)')
print('| config | ' + ' | '.join(SETS) + ' |'); print('|---|' + '---|' * len(SETS))
for c, last in rows.items():
    print('| %s | ' % c + ' | '.join(('%s/%s/%s' % (last[s]['morning_at_miss'], last[s]['noon_at_miss'], last[s]['afternoon_at_miss'])) if s in last else '-' for s in SETS) + ' |')
print('\nseconds per frame in the harness (3 processes, shared machine): median / 90% / max')
for c in rows:
    out = []
    for s in SETS:
        try:
            t = np.array([float(r['seconds']) for r in csv.DictReader(open('%s/work/r2/runs/%s/%s_frames.tsv' % (ROOT, c, s)), delimiter='\t')])
            out.append('%s %.1f/%.1f/%.1f' % (s, np.median(t), np.percentile(t, 90), t.max()))
        except FileNotFoundError: pass
    print('  %s: %s' % (c, '; '.join(out)))
