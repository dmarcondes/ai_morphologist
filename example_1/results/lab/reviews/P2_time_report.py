"""Reviewer P, round 2, 'time' task: assemble /tmp/p2/time/json/*.json (from P2_time_match.py) into /tmp/p2/time/RESULT.md.
python -B reviews/P2_time_report.py"""
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P2_time_match import SITES, resolve, OUT   # noqa: E402

# reliability rule, fixed before looking at the full set of results
NCC_MIN = 0.5; MARGIN = 0.10; PR_MIN = 2.0; AGREE = 3.0


def verdict(r):
    why = []
    if r['status'] != 'ok' or not r['cands']: return 'NOT FOUND', [r['status']]
    c = r['cands']; c1 = c[0]['ncc']; c2 = c[1]['ncc'] if len(c) > 1 else 0.0
    if c1 < NCC_MIN: why.append(f'weak (NCC {c1:.2f} < {NCC_MIN})')
    if c1-c2 < MARGIN: why.append(f'ambiguous (c1-c2 = {c1-c2:.3f} < {MARGIN})')
    if r['pr_r'] < PR_MIN: why.append(f'template ~one object (eff. objects {r["pr_r"]:.1f} < {PR_MIN})')
    if r.get('bin_vs_c1_mm', np.inf) > AGREE: why.append(f'binary-calcium search disagrees ({r.get("bin_vs_c1_mm", np.inf):.1f} mm)')
    return ('reliable' if not why else 'UNRELIABLE / not found'), why


def f(x, n=0): return f'{x:.{n}f}'


def main():
    S = resolve(); recs = []
    for grp, w, view, r, c, note in S:
        p = f'{OUT}/json/{w}_{view}_{r}.json'
        recs.append(json.load(open(p)) if os.path.exists(p) else dict(group=grp, w=w, view=view, row=r, col=c, note=note, status='missing'))
    L = []
    L.append('# Reviewer P round 2 -- recent site -> same place in the prior (same view)\n')
    L.append('Scripts: `reviews/P2_time_match.py` (computation + sheets), `reviews/P2_time_report.py` (this file). '
             'Per-site raw numbers: `/tmp/p2/time/json/<w>_<view>_<row>.json`. Sheets: `/tmp/p2/time/<w>_<view>_<row>.png`.\n')
    L.append('## Main table\n')
    L.append('Coordinates are (row, col) pixels of the native image. Shift = displacement of the candidate from the lab nipple-frame '
             'guess, in mm along the prior image axes (dy, dx) and its length. rot = rotation (deg) applied to the prior crop (see conventions). '
             'mass = calcium mass in the 16x16 mm window (log units x mm2); obj = connected objects above threshold (centroid in window); '
             'strokes = paint strokes (entries of the target `mc` list, centroid in window); ans = operator answers (mc score >= mc_threshold). '
             'Prior values are taken in the window at candidate 1 (rotated as candidate 1). eff = effective number of calcium objects '
             'in the recent window ((sum m)^2/sum m^2). p99 = 99th percentile of the NCC map (background level). bin = distance (mm) '
             'between candidate 1 and the top candidate of the same search on the binary calcium image.\n')
    L.append('| # | site (recent r,c) | group | nipple-frame guess (prior r,c) | cand 1: prior r,c / NCC / shift dy,dx mm (len) / rot | '
             'cand 2: prior r,c / NCC / shift (len) / rot | NCC c3 | p99 | eff | bin mm | mass rec/pri | obj rec/pri | strokes rec/pri | ans rec/pri | verdict |')
    L.append('|' + '---|'*15)
    unrel = []
    for i, r in enumerate(recs, 1):
        site = f'{r["w"]} {r["view"]} ({r["row"]},{r["col"]})'
        if r['status'] == 'missing':
            L.append(f'| {i} | {site} | {r["group"]} | | | | | | | | | | | | missing |'); continue
        g = r['guess']; c = r['cands']

        def cs(j):
            if len(c) <= j: return '-'
            x = c[j]; return (f'({f(x["prior_rc"][0])},{f(x["prior_rc"][1])}) / {x["ncc"]:.3f} / '
                              f'{x["shift_mm"][0]:+.1f},{x["shift_mm"][1]:+.1f} ({x["shift_norm"]:.1f}) / {x["a"]:+d}')
        v, why = verdict(r); r['verdict'] = v; r['why'] = why
        if v != 'reliable': unrel.append((i, site, r['group'], why))
        L.append(f'| {i} | {site} | {r["group"]} | ({f(g[0])},{f(g[1])}){"" if r["guess_in_breast"] else " OUTSIDE breast"} | {cs(0)} | {cs(1)} | '
                 f'{c[2]["ncc"]:.3f} | {r.get("ncc_p99", np.nan):.2f} | {r["pr_r"]:.1f} | {r.get("bin_vs_c1_mm", np.nan):.1f} | '
                 f'{r["mass_r"]:.3f}/{r.get("mass_p", np.nan):.3f} | {r["nobj_r"]}/{r.get("nobj_p", "-")} | '
                 f'{r["strokes_r"]}/{r.get("strokes_p", "-")} | {r["answers_r"]}/{r.get("answers_p", "-")} | {v} |'
                 if len(c) >= 3 else
                 f'| {i} | {site} | {r["group"]} | ({f(g[0])},{f(g[1])}) | {cs(0)} | {cs(1)} | - | {r.get("ncc_p99", np.nan):.2f} | '
                 f'{r.get("pr_r", 0):.1f} | - | {r.get("mass_r", 0):.3f}/{r.get("mass_p", np.nan):.3f} | {r.get("nobj_r", "-")}/{r.get("nobj_p", "-")} | '
                 f'{r.get("strokes_r", "-")}/{r.get("strokes_p", "-")} | {r.get("answers_r", "-")}/{r.get("answers_p", "-")} | {v} |')
    L.append('\n## Supplementary: the same search with a 32 x 32 mm template\n')
    L.append('Not part of the requested method; reported because most 16 mm windows hold only one or two calcium objects. '
             '"supports" = the 32 mm search is itself unambiguous (NCC >= 0.5, c1-c2 >= 0.10) and its candidate 1 lies within '
             f'{AGREE:.0f} mm of the 16 mm candidate 1 or 2 (which one is given).\n')
    L.append('| # | site | 32 mm c1: prior r,c / NCC / shift (len) / rot | 32 mm c2 NCC | dist to 16 mm c1 / c2 (mm) | p99 | reading |')
    L.append('|---|---|---|---|---|---|---|')
    for i, r in enumerate(recs, 1):
        cx = r.get('cands_ctx', [])
        if not cx: L.append(f'| {i} | {r["w"]} {r["view"]} ({r["row"]},{r["col"]}) | - | - | - | - | - |'); continue
        x = cx[0]; c2 = cx[1]['ncc'] if len(cx) > 1 else 0.0
        d1 = x.get('d_c1_mm', np.nan)
        d2 = float(np.hypot(*(np.array(x['prior_rc'])-np.array(r['cands'][1]['prior_rc'])))*r['px_p']) if len(r.get('cands', [])) > 1 else np.nan
        unamb = x['ncc'] >= NCC_MIN and x['ncc']-c2 >= MARGIN
        rd = ('supports 16 mm cand 1' if unamb and d1 <= AGREE else 'supports 16 mm cand 2' if unamb and d2 <= AGREE else
              'unambiguous, but at neither 16 mm candidate' if unamb else 'ambiguous too')
        r['ctx_reading'] = rd
        L.append(f'| {i} | {r["w"]} {r["view"]} ({r["row"]},{r["col"]}) | ({f(x["prior_rc"][0])},{f(x["prior_rc"][1])}) / {x["ncc"]:.3f} / '
                 f'{x["shift_mm"][0]:+.1f},{x["shift_mm"][1]:+.1f} ({x["shift_norm"]:.1f}) / {x["a"]:+d} | {c2:.3f} | {d1:.1f} / {d2:.1f} | '
                 f'{r.get("ncc_p99_ctx", np.nan):.2f} | {rd} |')
    L.append('\n## Same window at the lab nipple-frame guess (no rotation), for comparison\n')
    L.append('| # | site | mass prior | obj prior | strokes prior | ans prior | site note |')
    L.append('|---|---|---|---|---|---|---|')
    for i, r in enumerate(recs, 1):
        if r['status'] == 'missing': continue
        L.append(f'| {i} | {r["w"]} {r["view"]} ({r["row"]},{r["col"]}) | {r["mass_p0"]:.3f} | {r["nobj_p0"]} | {r["strokes_p0"]} | {r["answers_p0"]} | {r["note"]} |')
    L.append('\n## Prior paint (radiologist strokes on the prior) within 30 mm of the nipple-frame guess\n')
    L.append('Strokes clustered by single linkage at 3 mm; up to 4 nearest clusters: centre (prior r,c), number of strokes, distance to the '
             'guess and to candidate 1 (mm).\n')
    L.append('| # | site | prior strokes in image | clusters within 30 mm |')
    L.append('|---|---|---|---|')
    for i, r in enumerate(recs, 1):
        if r['status'] == 'missing': continue
        cl = r['paint_clusters']
        s = '; '.join(f'({f(e["centre"][0])},{f(e["centre"][1])}) n={e["n"]} d_guess={e["d_guess_mm"]:.1f} d_c1={e.get("d_c1_mm", np.nan):.1f}'
                      for e in cl[:4]) or 'none'
        if len(cl) > 4: s += f'; (+{len(cl)-4} more)'
        L.append(f'| {i} | {r["w"]} {r["view"]} ({r["row"]},{r["col"]}) | {r["n_prior_strokes_total"]} | {s} |')
    L.append('\n## Consistency of sites in the same recent image\n')
    by = {}
    for i, r in enumerate(recs, 1):
        if r.get('cands'): by.setdefault((r['w'], r['view']), []).append((i, r))
    for (w, v), lst in by.items():
        if len(lst) < 2: continue
        for a in range(len(lst)):
            for b in range(a+1, len(lst)):
                (i, ra), (j, rb) = lst[a], lst[b]
                d = np.hypot(*(np.array(ra['cands'][0]['shift_mm'])-np.array(rb['cands'][0]['shift_mm'])))
                L.append(f'- {w} {v}: site #{i} vs #{j}: candidate-1 shifts differ by {d:.1f} mm, rotations {ra["cands"][0]["a"]:+d} vs '
                         f'{rb["cands"][0]["a"]:+d} deg (verdicts: {ra["verdict"]}, {rb["verdict"]}).')
    L.append('\n## Unreliable matches (treat as "not found")\n')
    for i, site, grp, why in unrel: L.append(f'- #{i} {site} [{grp}]: ' + '; '.join(why) + f' -- 32 mm search: {recs[i-1].get("ctx_reading", "-")}')
    rel = [f'#{i} {r["w"]} {r["view"]} ({r["row"]},{r["col"]})' for i, r in enumerate(recs, 1) if r.get('verdict') == 'reliable']
    L.append(f'\nReliable by the rule: {", ".join(rel) if rel else "none"}.\n')
    L.append('Caveat on NCC: it does not depend on amplitude. A "reliable" geometric match can be made of much fainter prior specks; '
             'compare the calcium masses (prior/recent at candidate 1) and the shared-scale calcium panels of the sheets:')
    for i, r in enumerate(recs, 1):
        if r.get('verdict') == 'reliable':
            L.append(f'- #{i} {r["w"]} {r["view"]} ({r["row"]},{r["col"]}): calcium mass prior/recent = {r["mass_p"]:.3f}/{r["mass_r"]:.3f} '
                     f'= {r["mass_p"]/max(r["mass_r"], 1e-9):.2f}; objects {r["nobj_p"]}/{r["nobj_r"]}.')
    L.append('')
    L.append('## Sheets\n')
    for r in recs: L.append(f'- `/tmp/p2/time/{r["w"]}_{r["view"]}_{r["row"]}.png`')
    L.append(open(f'{OUT}/choices.md').read() if os.path.exists(f'{OUT}/choices.md') else '')
    open(f'{OUT}/RESULT.md', 'w').write('\n'.join(L)+'\n')
    print('\n'.join(L[:60]))


if __name__ == '__main__':
    main()
