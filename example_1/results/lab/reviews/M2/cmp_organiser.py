# cmp_organiser.py : organiser_runs/round_2/outputs/<w>/<im>.npz vs the lab's work/r2/out_FINAL/<w>.pkl (r2_run.py format),
# and organiser errors_by_woman.csv / logs vs work/r2/eval_FINAL.txt. Read-only on the lab; prints to stdout.
# Run: PYTHONDONTWRITEBYTECODE=1 python -I reviews/M2/cmp_organiser.py  (from the lab root)
import numpy as np, pickle, json, csv, re, sys
from scipy import ndimage as ndi
L = '/lab'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
W = ['w%02d' % i for i in range(1, 39)]
tot = dict(img=0, nreg_diff=0, nmc_diff=0, nmc_ans_diff=0, thr_diff=0)
dcen = 0.0; dsc = 0.0; dmc = 0.0; dthr = 0.0; nreg_all = 0; nreg_ans = 0; nmc_ans_all = 0
for w in W:
    r = pickle.load(open(f'{L}/work/r2/out_FINAL/{w}.pkl', 'rb'))
    for im in IM:
        tot['img'] += 1
        d = np.load(f'{L}/organiser_runs/round_2/outputs/{w}/{im}.npz')
        lab = d['region_labels']; n = int(lab.max()); sc = np.asarray(d['region_scores'], float)
        cen = ndi.center_of_mass(lab > 0, lab, range(1, n+1)) if n else []
        A = [(c[0], c[1], float(sc[k])) for k, c in enumerate(cen)]
        B = r[im]['regs']
        rt_o = float(d['region_threshold']); rt_l = float(r[im]['region_threshold'])
        mt_o = float(d['mc_threshold']); mt_l = float(r[im]['mc_threshold'])
        dthr = max(dthr, abs(rt_o-rt_l), abs(mt_o-mt_l))
        if rt_o != rt_l or mt_o != mt_l: tot['thr_diff'] += 1
        nA = sum(a[2] >= rt_o for a in A); nB = sum(b[2] >= rt_l for b in B)
        nreg_all += len(A); nreg_ans += nA
        if len(A) != len(B) or nA != nB:
            tot['nreg_diff'] += 1; print('REGION COUNT', w, im, 'org', len(A), nA, 'lab', len(B), nB)
        else:
            for a, b in zip(A, B):
                dcen = max(dcen, abs(a[0]-b[0]), abs(a[1]-b[1])); dsc = max(dsc, abs(a[2]-b[2]))
        mo = np.asarray(d['mc'], float).reshape(-1, 3); ml = np.asarray(r[im]['mc'], float).reshape(-1, 3)
        ao = int((mo[:, 2] >= mt_o).sum()); al = int((ml[:, 2] >= mt_l).sum()); nmc_ans_all += ao
        if mo.shape != ml.shape:
            tot['nmc_diff'] += 1; print('MC COUNT', w, im, 'org', mo.shape[0], 'lab', ml.shape[0])
        else:
            dmc = max(dmc, float(np.abs(mo-ml).max()) if mo.size else 0.0)
        if ao != al: tot['nmc_ans_diff'] += 1; print('MC ANSWERED', w, im, 'org', ao, 'lab', al)
print('images compared', tot['img'])
print('images with different region count (all / >= threshold):', tot['nreg_diff'])
print('regions in organiser outputs: all', nreg_all, 'at/above region_threshold', nreg_ans)
print('max |centroid diff| px %.3g, max |region score diff| %.3g' % (dcen, dsc))
print('images with different mc array length:', tot['nmc_diff'], ' with different number of mc >= mc_threshold:', tot['nmc_ans_diff'])
print('mc answered (>= mc_threshold) total, organiser:', nmc_ans_all)
print('max |mc diff| (rows, cols, scores) %.3g' % dmc)
print('images with different thresholds:', tot['thr_diff'], ' max |thr diff| %.3g' % dthr)
# errors per woman: organiser csv vs lab eval_FINAL.txt
O = {row['woman']: row for row in csv.DictReader(open(f'{L}/organiser_runs/round_2/errors_by_woman.csv'))}
ev = open(f'{L}/work/r2/eval_FINAL.txt').read().splitlines()
miss = {w: 0 for w in W}; fal = {w: 0 for w in W}
for ln in ev:
    m = re.match(r'\s*MISS\s+(w\d+) \S+: (\d+) of', ln)
    if m: miss[m.group(1)] += int(m.group(2))
    m = re.match(r'\s*FALSE\s+(w\d+) ', ln)
    if m: fal[m.group(1)] += 1
print('lab eval_FINAL header:', ev[0])
nd = 0
for w in W:
    o = O[w]
    if int(o['target_regions_not_found']) != miss[w] or int(o['false_regions']) != fal[w]:
        nd += 1; print('ERR DIFF', w, 'org miss/false', o['target_regions_not_found'], o['false_regions'], 'lab', miss[w], fal[w])
print('women with different miss/false counts:', nd)
print('organiser totals: miss', sum(int(O[w]['target_regions_not_found']) for w in W), 'false', sum(int(O[w]['false_regions']) for w in W),
      'women missed', [w for w in W if O[w]['woman_missed'] == 'True'], 'false women', [w for w in W if O[w]['woman_false'] == 'True'])
print('lab totals: miss', sum(miss.values()), 'false', sum(fal.values()))
# per-image organiser logs vs lab eval lines
for w in W:
    J = json.load(open(f'{L}/organiser_runs/round_2/logs/{w}.json'))
    for im, p in J['per_image'].items():
        if 'false_regions' in p:
            lf = sum(1 for ln in ev if re.match(rf'\s*FALSE\s+{w} {im} ', ln))
            lm = sum(int(m.group(1)) for ln in ev for m in [re.match(rf'\s*MISS\s+{w} {im}: (\d+) of', ln)] if m)
            if lf != p['false_regions'] or lm != p['target_regions'] - p['target_regions_found']:
                print('IMG DIFF', w, im, p, 'lab false', lf, 'miss', lm)
# times
T = [float(O[w]['time_s']) for w in W]; TL = [pickle.load(open(f'{L}/work/r2/out_FINAL/{w}.pkl', 'rb'))['time'] for w in W]
print('organiser time median %.1f max %.1f ; lab out_FINAL time median %.1f max %.1f' % (np.median(T), max(T), np.median(TL), max(TL)))
# prior regions count
pri = 0
for w in W:
    for im in ['CC_prior', 'MLO_prior']:
        d = np.load(f'{L}/organiser_runs/round_2/outputs/{w}/{im}.npz'); pri += int((np.asarray(d['region_scores']) >= float(d['region_threshold'])).sum())
print('organiser regions on priors (>= threshold):', pri)
