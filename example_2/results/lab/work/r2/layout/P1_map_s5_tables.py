# Derived from reviews/P1_map_s5_tables.py by referee P (copied unchanged except: output dir /lab/work/r2/layout/out -> work/r2/layout/out).
"""Stage 5: compact per-site table and label-confusion summary for RESULTS.md -> /lab/work/r2/layout/out/site_table.md"""
import csv, collections
R = list(csv.DictReader(open('/lab/work/r2/layout/out/sites.csv')))
out = ['| session | site | n frames | labels (counts) | rel. size mean (sd) | in view (>=0.5AT inside) | in view, no box |', '|---|---|---|---|---|---|---|']
conf = collections.Counter(); minority = collections.Counter(); tot = 0
for r in R:
    out.append(f"| {r['sess']} | {r['site']} | {r['n_frames']} | {r['classes'].replace('_plastic','P').replace('_metal','M')} | {float(r['rel_size_mean']):.2f} ({float(r['rel_size_sd']):.2f}) | {r['in_view']} | {r['in_view_unboxed']} |")
    cl = dict((c.split(':')[0], int(c.split(':')[1])) for c in r['classes'].split(';'))
    maj = r['majority']; tot += sum(cl.values())
    for c, n in cl.items():
        if c != maj:
            conf[(maj, c)] += n; minority[r['sess']] += n
out.append('')
out.append(f'Label disagreements (box label != site majority): {sum(conf.values())} of {tot} boxes; by session {dict(minority)}')
out.append('Pairs (majority -> other label): ' + ', '.join(f'{a}->{b}: {n}' for (a, b), n in conf.most_common()))
open('/lab/work/r2/layout/out/site_table.md', 'w').write('\n'.join(out)); print('\n'.join(out[-2:]))
