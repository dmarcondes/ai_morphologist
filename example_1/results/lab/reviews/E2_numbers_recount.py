"""Reviewer E2 helper: recount quantitative claims of reports/FINAL_REPORT.md from lab output files.
Read-only on the lab; prints results to stdout (redirected to /tmp/reviewE2/numbers/recount.txt)."""
import csv, json, re, statistics, sys
from pathlib import Path
import numpy as np

LAB = Path('/lab')
R2 = LAB / 'work' / 'r2'
ORG = LAB / 'organiser_runs' / 'round_2'


def hdr(s):
    print('\n=== ' + s)


# 1. organiser errors_by_woman.csv against eval_FINAL.txt
hdr('organiser errors_by_woman.csv vs eval_FINAL.txt')
rows = list(csv.DictReader(open(ORG / 'errors_by_woman.csv')))
tot_t = sum(int(r['target_regions']) for r in rows)
miss = sum(int(r['target_regions_not_found']) for r in rows)
false = sum(int(r['false_regions']) for r in rows)
wm = [r['woman'] for r in rows if r['woman_missed'] == 'True']
wf = [r['woman'] for r in rows if r['woman_false'] == 'True']
print(f'targets {tot_t}; missed {miss}; false {false}; women missed {wm}; false women {wf}')
csv_false = {r['woman']: int(r['false_regions']) for r in rows if int(r['false_regions'])}
csv_miss = {r['woman']: int(r['target_regions_not_found']) for r in rows if int(r['target_regions_not_found'])}
ev = open(R2 / 'eval_FINAL.txt').read().splitlines()
ev_false, ev_miss = {}, {}
ev_false_list = []
for l in ev:
    m = re.match(r'\s*FALSE (w\d+) (\S+) \((\d+),(\d+)\) score ([-\d.]+)', l)
    if m:
        ev_false[m[1]] = ev_false.get(m[1], 0) + 1
        ev_false_list.append((m[1], m[2], int(m[3]), int(m[4]), float(m[5])))
    m = re.match(r'\s*MISS\s+(w\d+) (\S+):', l)
    if m:
        ev_miss[m[1]] = ev_miss.get(m[1], 0) + 1
print('per-woman false equal:', csv_false == ev_false, csv_false)
print('per-woman missed equal:', csv_miss == ev_miss, csv_miss)
with_t = {r['woman'] for r in rows if int(r['target_regions'])}
print('false on women with targets', sum(v for k, v in csv_false.items() if k in with_t),
      'without', sum(v for k, v in csv_false.items() if k not in with_t))
times = [float(r['time_s']) for r in rows]
mem = [int(r['peak_memory_mb']) for r in rows]
print(f'organiser time median {statistics.median(times):.1f} s max {max(times)} s; memory median {statistics.median(mem)} max {max(mem)} MB')

# organiser logs and npz: per-image false regions, calcification count, prior regions, false-region centroids
hdr('organiser logs / npz outputs')
n_mc = 0; n_prior_regions = 0; per_img_false = {}
for w in sorted(p.name for p in (ORG / 'outputs').iterdir()):
    lg = json.load(open(ORG / 'logs' / f'{w}.json'))
    for img, d in lg['per_image'].items():
        n_mc += d.get('calcifications_answered', 0)
        if img.endswith('prior'):
            n_prior_regions += d.get('regions_answered', 0)
        if d.get('false_regions'):
            per_img_false[(w, img)] = d['false_regions']
print('calcifications answered (logs):', n_mc, '| regions on priors (logs):', n_prior_regions)
ev_img = {}
for w, img, y, x, s in ev_false_list:
    ev_img[(w, img)] = ev_img.get((w, img), 0) + 1
print('per-image false equal (logs vs eval_FINAL):', per_img_false == ev_img)
# centroids of answered recent regions; match eval false list by position (within 3 px) and score
unmatched = []
for w, img, y, x, s in ev_false_list:
    d = np.load(ORG / 'outputs' / w / f'{img}.npz')
    lab = d['region_labels']; sc = d['region_scores']; thr = float(d['region_threshold'])
    best = None
    for k in range(1, len(sc) + 1):
        if sc[k - 1] < thr:
            continue
        yy, xx = np.nonzero(lab == k)
        if yy.size == 0:
            continue
        cy, cx = yy.mean(), xx.mean()
        dd = np.hypot(cy - y, cx - x)
        if best is None or dd < best[0]:
            best = (dd, cy, cx, sc[k - 1])
    ok = best is not None and best[0] <= 3 and abs(best[3] - s) < 0.006
    print(f'  {w} {img} ({y},{x}) {s:.2f} -> organiser centroid ({best[1]:.0f},{best[2]:.0f}) score {best[3]:.2f} d {best[0]:.1f}px {"OK" if ok else "MISMATCH"}')
    if not ok:
        unmatched.append((w, img))
print('false regions not matched:', unmatched)

# 2. registration counts k10_measure_x1.txt
hdr('k10_measure_x1.txt registrations')
reg = []
for l in open(R2 / 'k10_measure_x1.txt'):
    m = re.match(r'\s+(w\d+) (CC|MLO)\s+\|\s+[-\d.]+ \|\s+\d+,\s+\d+ \|\s+\d+ \|\s+([-\d.e+]+) \|', l)
    if m:
        reg.append((m[1], m[2], float(m[3])))
print('pairs', len(reg))
for eps in (10, 1, 0.1, 0.01, 0.001):
    print(f'  NFA <= {eps}: {sum(1 for r in reg if r[2] <= eps)}')
print('  strict (<=0.01):', [f'{a} {b} {c:.2g}' for a, b, c in reg if c <= 0.01])
print('  w08 CC', [r for r in reg if r[0] == 'w08' and r[1] == 'CC'], 'w34 CC', [r for r in reg if r[0] == 'w34' and r[1] == 'CC'])

# 3. k9_log_X1d.txt groups
hdr('k9_log_X1d.txt')
tin = tout = din = dout = 0
for l in open(R2 / 'k9_log_X1d.txt'):
    m = re.match(r'\s+group .*score\s+[-\d.]+\s+(TARGET)?\s*\|.*-> (kept|UNCHANGED)', l)
    if m:
        if m[1]:
            tin += 1; din += m[2] == 'UNCHANGED'
        else:
            tout += 1; dout += m[2] == 'UNCHANGED'
print(f'in target regions {tin} dismissed {din}; outside {tout} dismissed {dout}; total {tin + tout}')

# 4. k24_rules.txt region moves by score
hdr('k24_rules.txt moves')
step = None
for l in open(R2 / 'k24_rules.txt'):
    if re.match(r'^K\d|^frame', l):
        step = l.split('[')[0].strip()
    if 'all other women' in l or 'women named' in l:
        moves = re.findall(r'([+-]) (w\d+ \w+) \((\d+),(\d+)\) ([\d.]+) ([TF])', l)
        for sgn, wi, y, x, s, tf in moves:
            pass
        if moves:
            low = [m for m in moves if float(m[4]) < 1.5]
            print(f'{step[:40]:40s} | {"named" if "named" in l else "other"}: moves {len(moves)} (in {sum(m[0]=="+" for m in moves)}, out {sum(m[0]=="-" for m in moves)}); score < 1.5: {len(low)}; >= 1.5: {[m[1]+" "+m[4]+m[5] for m in moves if float(m[4]) >= 1.5]}')

# 5. k7_nipple.txt
hdr('k7_nipple.txt')
mv = []; prom = []
for l in open(R2 / 'k7_nipple.txt'):
    m = re.search(r'^(w\d+ \S+).*prominence\s+([\d.]+) mm\s+moved\s+([\d.]+) mm', l)
    if m:
        mv.append((float(m[3]), m[1])); prom.append((float(m[2]), m[1]))
print('images', len(mv), 'median move', statistics.median(v for v, _ in mv))
for t in (5, 10, 20):
    print(f'  moved > {t} mm: {sum(v > t for v, _ in mv)}', sorted([(n, v) for v, n in mv if v > t], key=lambda z: -z[1]))
print('  prominence < 5 mm:', [(n, v) for v, n in prom if v < 5])

# 6. k19 score quantiles / threshold table recompute
hdr('k19_score_F.txt recompute')
txt = open(R2 / 'k19_score_F.txt').read()
tru = [float(v) for v in re.search(r'true regions, scores sorted: ([\d. ]+)', txt)[1].split()]
fal = [float(v) for v in re.search(r'false regions, scores sorted: ([\d. ]+)', txt)[1].split()]
print('n true', len(tru), 'n false', len(fal), 'true q25/50/75', np.percentile(tru, [25, 50, 75]).round(2),
      'false q25/50/75', np.percentile(fal, [25, 50, 75]).round(2), 'false max', max(fal))
print('true < 0.5:', sum(t < 0.5 for t in tru))
for th in (1, 2, 3, 5):
    print(f'  >= {th}: true {sum(t >= th for t in tru)} false {sum(f >= th for f in fal)}')

# 7. k18_tab_x1.txt tile counts
hdr('k18_tab_x1.txt tiles')
cnt = {}
for l in open(R2 / 'k18_tab_x1.txt'):
    m = re.search(r'\| (fine|body) \| C (\d+) U (\d+) T (\d+) of', l)
    if m:
        c = cnt.setdefault(m[1], [0, 0, 0])
        for i in range(3):
            c[i] += int(m[2 + i])
print('C/U/T by kind', cnt, 'total', sum(sum(v) for v in cnt.values()))
kinds = {}
for l in open(R2 / 'k18_tab_x1.txt'):
    m = re.search(r'\| (fine|body) \| read T \(([^)]+)\)', l)
    if m:
        kinds[(m[1], m[2])] = kinds.get((m[1], m[2]), 0) + 1
print('tissue kinds', kinds)

# 8. k1_objects_x1 unanswered
hdr('k1_objects_x1.txt unanswered >= 1.5 mm')
un = [l for l in open(R2 / 'k1_objects_x1.txt') if 'unanswered:' in l]
print('unanswered', len(un), 'in target region', sum(' inreg 1 ' in l for l in un), 'no objects', sum(' objects 0 ' in l for l in un))

# 9. errors_F.txt
hdr('errors_F.txt')
ef = open(R2 / 'errors_F.txt').read().splitlines()
print('MISS', sum(l.startswith('MISS') for l in ef), 'FALSE', sum(l.startswith('FALSE') for l in ef))
for l in ef:
    m = re.match(r'FALSE (w\d+ \S+) \((\d+),(\d+)\).*group k (\d+) r ([\d.]+).*registered rule: old (\d+) new (\d+)', l)
    if m:
        print(f'  {m[1]} ({m[2]},{m[3]}) k {m[4]} r {m[5]} old {m[6]} new {m[7]} old+new {int(m[6]) + int(m[7])}')
for l in ef:
    m = re.match(r'FALSE (w\d+ \S+) \((\d+),(\d+)\).*border distance (\d+) mm', l)
    if m:
        print(f'  border distance {m[1]} ({m[2]},{m[3]}): {m[4]} mm')

# 10. k21_R_x1 m=k answers
hdr('k21_R_x1.txt m = k answered groups')
ans = [l for l in open(R2 / 'k21_R_x1.txt') if re.search(r'\| (answer|-) \| (target|-)\s*$', l)]
a = [l for l in ans if '| answer |' in l]
print('m=k groups listed', len(ans), 'answered', len(a), 'answered in target', sum(l.rstrip().endswith('target') for l in a))

# 11. k10_new tables: Q_NEW counts (bodies >= 1 mm2, NFA_reg <= 0.01)
hdr('k10_new_*: forward outside / reversed, area >= 1 mm2, NFA_reg <= 0.01')
for f in ('k10_new_b3.txt', 'k10_new_x1.txt'):
    sec = None; res = {}
    for l in open(R2 / f):
        if l.startswith('  area'):
            sec = 'NEW'
        if l.startswith("NEW'"):
            sec = "NEW'"
        m = re.match(r'\s+([\d.]+)-\s*([\d.]+) \| \(0, 0.01\] \|\s+(\d+)/\s*(\d+) \|\s+(\d+)/\s*(\d+) \|\s+(\d+)/\s*(\d+)', l)
        if m and sec and float(m[1]) >= 1.0:
            r = res.setdefault(sec, [0, 0, 0, 0])
            r[0] += int(m[3]); r[1] += int(m[4]); r[2] += int(m[7]); r[3] += int(m[8])
    print(f, {k: f'forward {v[0]}/{v[1]}, reversed {v[2]}/{v[3]}' for k, v in res.items()})

# 12. k23_tiny
hdr('k23_tiny.txt')
t = open(R2 / 'k23_tiny.txt').read()
nums = [tuple(map(int, m)) for m in re.findall(r'(\d+) strokes, (\d+) under', t)]
print(nums, 'sum of first three', sum(n[0] for n in nums[:3]), sum(n[1] for n in nums[:3]))
