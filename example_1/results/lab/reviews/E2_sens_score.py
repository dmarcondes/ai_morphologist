"""Reviewer E2 sensitivity: scorer (adapted from reviews/E_scoring_count.py) and result table.

  python3 -P -B E2_sens_score.py validate     score organiser_runs/round_2/outputs, compare with errors_by_woman.csv and logs/*.json
  python3 -P -B E2_sens_score.py table        score every finished variant in /tmp/reviewE2/sens, write RESULT.md + results.json

Matching (PROBLEM.md, organiser README): answer region = label with score >= region_threshold (non-empty); its centroid is
matched to the target region nearest to it (distance 0 if the centroid's pixel is inside the target, else the distance in mm
to the nearest target pixel centre); it finds that target if the distance <= 2 mm; each target is found once, by the
highest-scoring candidate; every other answer region on a recent image is false. A woman is diagnosed if any answer region on
her recent images. A missing output (crash) = no answer region on that image."""
import os, sys, json, csv, pickle, glob
import numpy as np
from scipy import ndimage as ndi
L = '/lab'; ORG = L + '/organiser_runs/round_2'; ROOT = '/tmp/reviewE2/sens'
REC = ['CC_recent', 'MLO_recent']; W = ['w%02d' % i for i in range(1, 39)]
S8 = np.ones((3, 3), bool)


def targets():
    f = f'{ROOT}/targets.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    T = {}
    for w in W:
        for im in REC:
            t = np.load(f'{L}/data/{w}/{im}_target.npz'); px = json.load(open(f'{L}/data/{w}/{im}.json'))['pixel_size_mm']
            c8, n8 = ndi.label(t['region_mask'], S8); tg = []
            for j, sl in enumerate(ndi.find_objects(c8), 1):
                mm = c8[sl] == j; er = mm & ~ndi.binary_erosion(mm); by, bx = np.nonzero(er); ys, xs = np.nonzero(mm)
                tg.append(dict(id=j, sl=(sl[0].start, sl[1].start), mm=mm, by=by+sl[0].start, bx=bx+sl[1].start,
                               cy=float(ys.mean()+sl[0].start), cx=float(xs.mean()+sl[1].start)))
            T[(w, im)] = dict(px=px, tg=tg)
    pickle.dump(T, open(f, 'wb')); return T


def dist(cy, cx, g, px):
    y, x = int(round(cy))-g['sl'][0], int(round(cx))-g['sl'][1]
    if 0 <= y < g['mm'].shape[0] and 0 <= x < g['mm'].shape[1] and g['mm'][y, x]: return 0.0
    return float(np.sqrt(((g['by']-cy)**2+(g['bx']-cx)**2).min())*px)


def regions(f):
    if not os.path.exists(f): return None
    o = np.load(f); lab = o['region_labels']; sc = np.asarray(o['region_scores'], float); thr = float(o['region_threshold'])
    n = int(lab.max()); yy, xx = np.nonzero(lab); lv = lab[yy, xx]
    cnt = np.bincount(lv, minlength=n+1); sy = np.bincount(lv, yy, minlength=n+1); sx = np.bincount(lv, xx, minlength=n+1)
    assert len(sc) == n, (f, len(sc), n)
    return [dict(k=k, cy=sy[k]/cnt[k], cx=sx[k]/cnt[k], score=float(sc[k-1])) for k in range(1, n+1) if cnt[k] > 0 and sc[k-1] >= thr]


def score(outdir):
    T = targets(); per = {}; img = {}; missed = []; false = []; found = []
    for w in W:
        tn = nf = fa = nans = 0
        for im in REC:
            t = T[(w, im)]; ans = regions(f'{outdir}/{w}/{im}.npz') or []
            cand = {}; fi = 0
            for r in ans:
                ds = [dist(r['cy'], r['cx'], g, t['px']) for g in t['tg']]
                j = int(np.argmin(ds)) if ds else None
                if j is not None and ds[j] <= 2.0: cand.setdefault(j, []).append(r)
                else: false.append(dict(woman=w, image=im, cy=round(float(r['cy']), 1), cx=round(float(r['cx']), 1), score=round(r['score'], 3), why='no target within 2 mm'))
            for j, lst in cand.items():
                lst = sorted(lst, key=lambda r: -r['score'])
                found.append(dict(woman=w, image=im, target=t['tg'][j]['id'], score=round(lst[0]['score'], 3)))
                for r in lst[1:]:
                    false.append(dict(woman=w, image=im, cy=round(float(r['cy']), 1), cx=round(float(r['cx']), 1), score=round(r['score'], 3), why=f'second on T{t["tg"][j]["id"]}'))
            for j, g in enumerate(t['tg']):
                if j not in cand: missed.append(dict(woman=w, image=im, target=g['id'], cy=round(g['cy']), cx=round(g['cx'])))
            nfi = sum(len(l)-1 for l in cand.values()) + sum(1 for r in ans) - sum(len(l) for l in cand.values())
            img[(w, im)] = dict(target_regions=len(t['tg']), target_regions_found=len(cand), false_regions=nfi, regions_answered=len(ans))
            tn += len(t['tg']); nf += len(t['tg'])-len(cand); fa += nfi; nans += len(ans)
        has = tn > 0
        per[w] = dict(target_regions=tn, target_regions_not_found=nf, false_regions=fa, has_suspicious_region=has, diagnosed=nans > 0,
                      woman_missed=has and nans == 0, woman_false=(not has) and nans > 0)
    tot = dict(missed=sum(p['target_regions_not_found'] for p in per.values()), false=sum(p['false_regions'] for p in per.values()),
               women_missed=sum(p['woman_missed'] for p in per.values()), false_women=sum(p['woman_false'] for p in per.values()),
               targets=sum(p['target_regions'] for p in per.values()))
    return dict(per=per, img=img, missed=missed, false=false, found=found, tot=tot)


def validate():
    s = score(f'{ORG}/outputs'); dis = []
    org = {r['woman']: r for r in csv.DictReader(open(f'{ORG}/errors_by_woman.csv'))}
    for w in W:
        for k, v in s['per'][w].items():
            ov = org[w][k]; ov = (ov == 'True') if ov in ('True', 'False') else int(ov)
            if ov != v: dis.append((w, k, v, ov))
        lg = json.load(open(f'{ORG}/logs/{w}.json'))['per_image']
        for im in REC:
            for k, v in s['img'][(w, im)].items():
                if lg[im].get(k) != v: dis.append((w, im, k, v, lg[im].get(k)))
    summ = json.load(open(f'{ORG}/summary.json'))['errors (four kinds, never added together)']
    out = dict(totals=s['tot'], organiser_summary=summ, disagreements=dis, n_checked=38*7+38*2*4, missed=s['missed'], false=s['false'])
    json.dump(out, open(f'{ROOT}/validate_scorer.json', 'w'), indent=1, default=str)
    print(json.dumps(dict(totals=s['tot'], organiser=summ, disagreements=dis), default=str))
    return out


def same(a, b, px=0.07, tol_mm=1.0):
    return a['woman'] == b['woman'] and a['image'] == b['image'] and np.hypot(a['cy']-b['cy'], a['cx']-b['cx'])*px <= tol_mm


def table():
    import importlib.util
    sp = importlib.util.spec_from_file_location('E2setup', os.path.dirname(os.path.abspath(__file__)) + '/E2_sens_setup.py')
    st = importlib.util.module_from_spec(sp); sp.loader.exec_module(st)
    res = {}
    for v in st.ORDER:
        logs = sorted(glob.glob(f'{ROOT}/{v}/logs/w*.json'))
        if len(logs) < 38: res[v] = dict(status=f'incomplete {len(logs)}/38'); continue
        lg = [json.load(open(f)) for f in logs]
        s = score(f'{ROOT}/{v}/outputs')
        res[v] = dict(status='done', tot=s['tot'], per=s['per'], missed=s['missed'], false=s['false'], found=s['found'],
                      crashes=[(l['woman'], l['crash'][-300:]) for l in lg if l['crash']],
                      operator_errors=[(l['woman'], e) for l in lg for e in l.get('operator_errors', [])],
                      max_time=max((l['time_s'], l['woman']) for l in lg), max_cpu=max((l['cpu_s'], l['woman']) for l in lg),
                      max_mem=max((l['peak_memory_mb'], l['woman']) for l in lg), constant=lg[0].get('constant'))
    b = res.get('base')
    # base vs organiser, bit for bit
    if b and b['status'] == 'done':
        bad = []
        for w in W:
            for im in ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']:
                f1 = f'{ROOT}/base/outputs/{w}/{im}.npz'
                if not os.path.exists(f1): bad.append((w, im, 'missing')); continue
                x, y = np.load(f1), np.load(f'{ORG}/outputs/{w}/{im}.npz')
                for k in y.files:
                    if not (x[k].dtype == y[k].dtype and x[k].shape == y[k].shape and np.array_equal(x[k], y[k])): bad.append((w, im, k))
        b['bit_for_bit_vs_organiser'] = 'identical (38 women x 4 images x 5 arrays)' if not bad else bad
    for v, r in res.items():
        if v == 'base' or r['status'] != 'done' or not b or b['status'] != 'done': continue
        key = lambda d: (d['woman'], d['image'], d['target'])
        bm = {key(d) for d in b['missed']}; vm = {key(d) for d in r['missed']}
        r['newly_missed'] = sorted(vm-bm); r['newly_found'] = sorted(bm-vm)
        r['false_appear'] = [f for f in r['false'] if not any(same(f, g) for g in b['false'])]
        r['false_disappear'] = [g for g in b['false'] if not any(same(f, g) for f in r['false'])]
        mv = []                                                      # a false region that only moved (1-5 mm) is listed as moved
        for a in list(r['false_appear']):
            for d in list(r['false_disappear']):
                if same(a, d, tol_mm=5.0):
                    mv.append(dict(woman=a['woman'], image=a['image'], frm=(d['cy'], d['cx'], d['score']), to=(a['cy'], a['cx'], a['score'])))
                    r['false_appear'].remove(a); r['false_disappear'].remove(d); break
        r['false_moved'] = mv
        r['diag_change'] = [(w, b['per'][w]['diagnosed'], r['per'][w]['diagnosed'], b['per'][w]['has_suspicious_region'])
                            for w in W if b['per'][w]['diagnosed'] != r['per'][w]['diagnosed']]
    json.dump(res, open(f'{ROOT}/results.json', 'w'), indent=1, default=str)
    return res


def write_md(res):
    val = json.load(open(f'{ROOT}/validate_scorer.json')) if os.path.exists(f'{ROOT}/validate_scorer.json') else {}
    fmt = lambda t: f"{t['missed']} / {t['false']} / {t['women_missed']} / {t['false_women']}"
    o = ['# Sensitivity of the final operator (operators/final) to single constants - Reviewer E2 helper', '',
         'One constant changed per variant (defining line edited in a fresh copy), whole operator re-run on the 38 women, '
         'one fresh process per woman, 5 processes in parallel under nice on a shared, oversubscribed machine (wall times inflated; '
         'CPU time is the better measure). Counts: target regions not found / answer regions that found none / women with a '
         'suspicious region undiagnosed / women without one diagnosed (organiser round 2: 5 / 14 / 0 / 2).', '',
         '| variant | missed / false / women missed / false women | women that change | notes |', '|---|---|---|---|']
    for v, r in res.items():
        if r['status'] != 'done': o.append(f'| {v} | {r["status"]} | | |'); continue
        if v == 'base':
            o.append(f"| base | {fmt(r['tot'])} | - | bit-for-bit vs organiser: {'yes' if str(r.get('bit_for_bit_vs_organiser','')).startswith('identical') else 'NO'}; "
                     f"max CPU {r['max_cpu'][0]} s ({r['max_cpu'][1]}), max wall {r['max_time'][0]} s, max mem {r['max_mem'][0]} MB |"); continue
        ch = '; '.join(f"{w} {'undiagnosed->diagnosed' if not a else 'diagnosed->undiagnosed'} ({'has' if h else 'no'} target)" for w, a, c, h in r['diag_change']) or 'none'
        nt = []
        if r['newly_missed']: nt.append('newly missed ' + ', '.join(f'{w} {im} T{t}' for w, im, t in r['newly_missed']))
        if r['newly_found']: nt.append('newly found ' + ', '.join(f'{w} {im} T{t}' for w, im, t in r['newly_found']))
        nt.append(f"false +{len(r['false_appear'])} -{len(r['false_disappear'])}" + (f" (moved {len(r['false_moved'])})" if r['false_moved'] else ''))
        if r['crashes']: nt.append(f"CRASHES {len(r['crashes'])}")
        if r['operator_errors']: nt.append(f"operator caught errors {len(r['operator_errors'])}")
        nt.append(f"max CPU {r['max_cpu'][0]} s, wall {r['max_time'][0]} s, mem {r['max_mem'][0]} MB")
        o.append(f"| {v} | {fmt(r['tot'])} | {ch} | {'; '.join(nt)} |")
    o += ['', '## Details per variant (false regions: woman image (row, col px) score)', '']
    for v, r in res.items():
        if r['status'] != 'done': continue
        o.append(f"### {v}  ({r.get('constant') or 'unchanged'})")
        if v == 'base':
            o.append('- missed: ' + ', '.join(f"{d['woman']} {d['image']} T{d['target']} ({d['cy']},{d['cx']})" for d in r['missed']))
            o.append('- false: ' + ', '.join(f"{d['woman']} {d['image']} ({d['cy']},{d['cx']}) {d['score']}" for d in r['false']))
        else:
            o.append('- missed: ' + (', '.join(f"{d['woman']} {d['image']} T{d['target']}" for d in r['missed']) or 'none'))
            o.append('- false regions appearing: ' + (', '.join(f"{d['woman']} {d['image']} ({d['cy']},{d['cx']}) {d['score']} [{d['why']}]" for d in r['false_appear']) or 'none'))
            o.append('- false regions disappearing: ' + (', '.join(f"{d['woman']} {d['image']} ({d['cy']},{d['cx']}) {d['score']}" for d in r['false_disappear']) or 'none'))
            if r['false_moved']: o.append('- false regions moved 1-5 mm (same image): ' + ', '.join(f"{d['woman']} {d['image']} {d['frm']} -> {d['to']}" for d in r['false_moved']))
            if r['newly_missed'] or r['newly_found']: o.append('- target changes: newly missed ' + str(r['newly_missed']) + '; newly found ' + str(r['newly_found']))
            if r['crashes']: o.append(f"- crashes: {r['crashes']}")
            if r['operator_errors']: o.append(f"- errors caught inside the operator: {r['operator_errors'][:8]}")
        o.append('')
    if os.path.exists(f'{ROOT}/FIELD_EDGE/border.json'):
        bd = json.load(open(f'{ROOT}/FIELD_EDGE/border.json')); sm = bd['summary']
        o += ['## FIELD_EDGE: answers within 6 mm of the array border (all 4 images per woman; reviews/E2_sens_fieldedge.py)', '',
              f"- w13 CC_recent false region at (3089, 56): base {[(round(r['cy']), round(r['cx']), round(r['score'], 3)) for r in bd['w13_CC_recent_near_3089_56']['base']]}, "
              f"FIELD_EDGE {[(round(r['cy']), round(r['cx']), round(r['score'], 3)) for r in bd['w13_CC_recent_near_3089_56']['FIELD_EDGE']] or 'none (disappears)'}.",
              f"- Calcification answers (mc score >= mc_threshold) within 6 mm of the border: base {sm['n_base_calc_border']}; removed by FIELD_EDGE "
              f"{sm['calc_removed']} ({sm['calc_removed_on_paint']} with target paint (mc_mask) within 6 px, {sm['calc_removed']-sm['calc_removed_on_paint']} without); added {sm['calc_added']}.",
              f"- Answer regions within 6 mm of the border: base {sm['n_base_region_border']}; removed {sm['region_removed']} ({sm['region_removed_on_paint']} on paint); added {sm['region_added']}: "
              + ', '.join(f"{d['woman']} {d['image']} ({d['cy']},{d['cx']}) score {d['score']} edge {d['edge_mm']} mm paint {d['on_paint']}" for d in bd['region_removed']) + '.',
              '- Removed calcifications by image: ' + ', '.join(f"{k} {v}" for k, v in sorted(__import__('collections').Counter(f"{d['woman']} {d['image']}" for d in bd['calc_removed']).items())) + '.', '']
    o += ['## Harness validation', '',
          f"- Scorer (reviews/E2_sens_score.py, adapted from E_scoring_count.py) on organiser_runs/round_2/outputs: totals {val.get('totals')}; "
          f"disagreements with errors_by_woman.csv (7 fields x 38 women) and logs per recent image (4 fields x 76 images): {val.get('disagreements')}.",
          f"- Base copy run through the harness vs organiser outputs: {res.get('base', {}).get('bit_for_bit_vs_organiser')}.",
          '- Each variant copy: fresh copy of operators/final; exactly one line differs from the original (diff checked); all other files byte-identical; '
          'a fresh-process snapshot of all module-level constants and function defaults of the 8 modules (115 entries) differs from base only in the edited '
          'constant and what is derived from it at import (body.tail / particles.tail_fit default argument; detect._DY/_DX for _RING; _ANG on the same line '
          'unchanged). Each worker process asserts the loaded value again.',
          '- Lab rows checked: RLOC_15 gives 10 / 6 / 2 / 2 and Q_NEW_3of65 gives 7 / 14 / 1 / 2, as the lab reports.',
          '- Crashes: none in any variant; no exception caught and printed by the operator itself ("operator: ..." on stderr) in any run.',
          '- Run conditions: base w01-w18 ran with read-only copies (as the sandbox mounts them) (numba recompiles each process) while the shared '
          'machine was oversubscribed (load ~25): their wall and CPU times are inflated (base max wall 835 s, w08). The remaining jobs ran with writable '
          'copies (numba caches compiled code under NUMBA_CACHE_DIR, which does not change the computation: base w19-w38 are also bit-for-bit identical) '
          'at load ~7-10. Times and memory are from this harness (getrusage maxrss, CPU of the process), not the sandbox; all far below 30 min / 4 GB.',
          '- FIELD_EDGE was added at Reviewer E\'s request (code edit, asserted exactly once; no constant changes); RING_345/RING_567/LEVELS_2 were moved '
          'to the end of the queue (to be dropped if the whole queue exceeded ~5 h; it took 3 h, so all ran). Total 646 runs, 01:55-04:53.',
          '- Operator loaded with importlib from the copy\'s operator.py under a unique module name, copy directory first on sys.path, python -P (no cwd on path).',
          '- Not changed: particles.B_PRIOR / G_SHAPE tables (calibrated at T0 = 4) stay as they are in the T0 variants; temporal.R_LOC (= 20) stays in RLOC_15; '
          'in LEVELS_2 the registration NFA multiplier len(LEVELS) becomes 2 by the code itself.', '']
    open(f'{ROOT}/RESULT.md', 'w').write('\n'.join(o))


if __name__ == '__main__':
    if sys.argv[1] == 'validate': validate()
    else:
        res = table(); write_md(res)
        for v, r in res.items():
            print(v, r['status'], r.get('tot'), r.get('diag_change'), r.get('max_time'), r.get('max_mem'), r.get('crashes'), r.get('operator_errors'))
