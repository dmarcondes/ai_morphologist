"""Writes reviews/S_results/r2_rod.md from r2_rod.csv (primary, own-peak half-height objects) and r2_rod_strictHH.csv
(secondary, half-height as written). Run after r2_rod_measure.py (both rules)."""
import sys, csv, os
sys.dont_write_bytecode = True
import numpy as np

LAB = '/lab'
RES = LAB+'/reviews/S_results'
F5 = [('false', 'w23', 'CC', 1), ('false', 'w23', 'MLO', 1), ('false', 'w12', 'CC', 1), ('false', 'w12', 'CC', 2),
      ('false', 'w12', 'MLO', 1)]
NAMED = F5+[('false', 'w28', 'CC', 1), ('false', 'w34', 'CC', 1), ('found', 'w15', 'MLO', 1), ('found', 'w15', 'CC', 1),
            ('found', 'w03', 'CC', 1), ('found', 'w02', 'CC', 1), ('found', 'w02', 'MLO', 1), ('found', 'w23', 'CC', 1),
            ('found', 'w23', 'MLO', 1), ('found', 'w09', 'MLO', 1), ('found', 'w01', 'CC', 1)]
NUM = ['cy', 'cx', 'score', 'n', 'E1', 'E2', 'linearity', 'W_med_group', 'W_max', 'L_max', 'n_rod', 'rod_frac', 'coarse_frac',
       'fine_frac', 'satellites', 'beads_max', 'tram_obj', 'tram_line', 'line_len6', 'n_line6', 'line_thr', 'strict_frac6',
       'line_frac6', 'cont_pts_line', 'cont_lines_line', 'span_pts_line', 'span_lines_line', 'cont_pts_parab',
       'cont_lines_parab', 'span_pts_parab', 'span_lines_parab', 'n_seed', 'sdT', 'i', 'px']


def load(fn):
    rows = list(csv.DictReader(open(fn)))
    for r in rows:
        for k in NUM:
            try: r[k] = float(r[k])
            except (ValueError, KeyError): r[k] = np.nan
        r['key'] = (r['kind'], r['woman'], r['view'], int(r['i']))
    return rows


def f(x, p=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)): return '–'
    if isinstance(x, float) and x == int(x) and p == 0: return str(int(x))
    return f'{x:.{p}f}'


COLS = [('kind', None), ('woman', None), ('view', None), ('cy', 0), ('cx', 0), ('score', 2), ('n', 0), ('E1', 1),
        ('linearity', 2), ('W_med_group', 2), ('W_max', 2), ('n_rod', 0), ('rod_frac', 2), ('coarse_frac', 2),
        ('fine_frac', 2), ('satellites', 0), ('beads_max', 0), ('tram_obj', 0), ('tram_line', 0), ('line_len6', 1),
        ('cont_pts_line', 0), ('cont_lines_line', 0), ('span_pts_line', 1), ('span_lines_line', 1)]
HDR = ['kind', 'woman', 'view', 'cy', 'cx', 'score', 'n', 'E1 mm', 'lin E2/E1', 'med W', 'max W', 'n_rod', 'rod frac',
       'coarse frac', 'fine frac', 'sat', 'max beads', 'tram (i)', 'tram (ii)', 'line len 6mm', 'cont pts', 'cont lines',
       'span pts mm', 'span lines mm']


def table(rows, cols=COLS, hdr=HDR):
    out = ['| '+' | '.join(hdr)+' |', '|'+'---|'*len(hdr)]
    for r in rows:
        out.append('| '+' | '.join(r[c] if p is None else f(r[c], p) for c, p in cols)+' |')
    return '\n'.join(out)


def counts(rows, title):
    by = {r['key']: r for r in rows}
    fr = [by[k] for k in F5]
    tg = [r for r in rows if r['kind'] in ('found', 'missed')]
    of = [r for r in rows if r['kind'] == 'false' and r['key'] not in F5]
    pr = [r for r in rows if r['kind'] == 'prior']
    L = [f'**{title}**', '',
         f'Reference false regions (F5): {", ".join(f"{k[1]} {k[2]} ({by[k]["cy"]:.0f},{by[k]["cx"]:.0f})" for k in F5)}. '
         f'Targets: {len(tg)} (found {sum(r["kind"] == "found" for r in tg)}, missed {sum(r["kind"] == "missed" for r in tg)}). '
         f'"≥ thr" counts regions whose value is ≥ the smallest F5 value (a region with an undefined value is not counted).', '',
         '| sign | F5 values | thr = min F5 | targets ≥ thr (found / missed) | other false ≥ thr (of %d) | prior ≥ thr (of %d) | targets undefined |'
         % (len(of), len(pr)), '|---|---|---|---|---|---|---|']
    for key, lab, p in (('rod_frac', 'rod fraction', 2), ('coarse_frac', 'coarse fraction', 2), ('tram_obj', 'tram pairs (i)', 0),
                        ('tram_line', 'tram pairs (ii)', 0), ('span_pts_line', 'track span, points (mm)', 1),
                        ('span_lines_line', 'track span, line comps (mm)', 1), ('cont_pts_line', 'continuation count, points', 0),
                        ('cont_lines_line', 'continuation count, line comps', 0)):
        vals = [r[key] for r in fr]; fin = [v for v in vals if np.isfinite(v)]
        thr = min(fin) if fin else np.nan
        ge = lambda rr: [r for r in rr if np.isfinite(r[key]) and r[key] >= thr]
        g = ge(tg)
        L.append(f'| {lab} | {", ".join(f(v, p) for v in vals)} | {f(thr, p)} | {len(g)} ({sum(r["kind"] == "found" for r in g)} / '
                 f'{sum(r["kind"] == "missed" for r in g)}) | {len(ge(of))} | {len(ge(pr))} | {sum(not np.isfinite(r[key]) for r in tg)} |')
    # conjunctions
    rt = min(r['rod_frac'] for r in fr if np.isfinite(r['rod_frac']))
    lt = max(r['linearity'] for r in fr if np.isfinite(r['linearity']))
    cj = lambda rr: [r for r in rr if np.isfinite(r['rod_frac']) and np.isfinite(r['linearity']) and r['rod_frac'] >= rt and r['linearity'] <= lt]
    nF = len(cj(fr)); g = cj(tg)
    L += ['', f'Conjunction "rod fraction ≥ {rt:.2f} (min F5) AND linearity ≤ {lt:.2f} (max F5)": F5 {nF}/5; targets {len(g)} '
          f'(found {sum(r["kind"] == "found" for r in g)}, missed {sum(r["kind"] == "missed" for r in g)}): '
          f'{", ".join(f"{r["kind"]} {r["woman"]} {r["view"]}" for r in g) or "none"}; other false {len(cj(of))}/{len(of)}; prior {len(cj(pr))}/{len(pr)}.']
    for key, lab in (('tram_obj', '(i)'), ('tram_line', '(ii)')):
        h = lambda rr: [r for r in rr if np.isfinite(r[key]) and r[key] >= 1]
        g = h(tg)
        L.append(f'"tram pairs {lab} ≥ 1": F5 {len(h(fr))}/5 ({", ".join(f"{r["woman"]} {r["view"]} {int(r["i"])}" for r in h(fr)) or "none"}); '
                 f'targets {len(g)} (found {sum(r["kind"] == "found" for r in g)}, missed {sum(r["kind"] == "missed" for r in g)}): '
                 f'{", ".join(f"{r["kind"]} {r["woman"]} {r["view"]}" for r in g) or "none"}; other false {len(h(of))}/{len(of)}; prior {len(h(pr))}/{len(pr)}.')
    h = lambda rr: [r for r in rr if (np.isfinite(r['tram_obj']) and r['tram_obj'] >= 1) or (np.isfinite(r['tram_line']) and r['tram_line'] >= 1)]
    L.append(f'"tram pairs (i) or (ii) ≥ 1": F5 {len(h(fr))}/5; targets {len(h(tg))}; other false {len(h(of))}/{len(of)}; prior {len(h(pr))}/{len(pr)}.')
    return '\n'.join(L)


if __name__ == '__main__':
    P = load(f'{RES}/r2_rod.csv')
    S = load(f'{RES}/r2_rod_strictHH.csv') if os.path.exists(f'{RES}/r2_rod_strictHH.csv') else None
    notes = open(sys.argv[1]).read() if len(sys.argv) > 1 else ''
    by = {r['key']: r for r in P}
    named = [by[k] for k in NAMED if k in by]
    md = [open(sys.argv[2]).read() if len(sys.argv) > 2 else '# r2_rod',
          '', '## Table (primary: own-peak half-height objects), all regions, sorted by kind', '',
          'Columns: cy, cx = case centre of index.csv (prior: answer-region centroid); score = operator region score; n = objects; '
          'E1 = extent of object centroids along the principal axis; lin = E2/E1; med W / max W = median / max object width '
          '(2 × max EDT, mm); rod / coarse / fine frac = share of Σ area × mean T; sat = fine objects > 0.5 mm off the axis; '
          'max beads = max beadedness; tram (i) objects / (ii) line comps; line len 6mm = skeleton length of line comps '
          'within 6 mm (mm); cont pts / cont lines = answered points / line comps within 1 mm of the straight track extended '
          '15 mm, outside the group; span = track length with gaps ≤ 8 mm (points / line comps). Parabola variants, '
          'thresholds, sdT, E2 and the strict line-map coverage are in r2_rod.csv.', '',
          table(P), '',
          '## Named regions', '', table(named), '',
          '## Separation counts (primary objects)', '', counts(P, 'Primary (own-peak half-height objects)'), '']
    if S is not None:
        md += ['## Separation counts (secondary: half-height set exactly as written, r2_rod_strictHH.csv)', '',
               counts(S, 'Secondary (strict half-height objects)'), '',
               '### Named regions, strict half-height objects', '',
               table([{r['key']: r for r in S}[k] for k in NAMED]), '']
    md += [notes]
    open(f'{RES}/r2_rod.md', 'w').write('\n'.join(md))
    print('written', len(P), 'rows')
