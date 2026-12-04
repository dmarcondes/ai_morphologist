"""Task 4: tables from /tmp/revP/thermal/targets.pkl -> /tmp/revP/thermal/tables.md (+ printed)"""
import numpy as np, pickle
O = '/tmp/revP/thermal'
R = pickle.load(open(f'{O}/targets.pkl', 'rb'))
VAR = [('s_own', 's, own scale, offset allowed'), ('tau_own', 'tau, own scale, offset allowed'),
       ('s_wide', 's, own scale, offset allowed, search radius >= 12 px'), ('tau_wide', 'tau, own scale, search radius >= 12 px'),
       ('s_cen', 's, own scale, centred (<= max(1.5, r/3))'), ('tau_cen', 'tau, own scale, centred'),
       ('s_lab', "s, lab geometry (r=box half, 1.3-2r, <= r/3)"), ('tau_lab', "tau, lab geometry (= lab's measurement)")]

def stats(rows, v):
    if not rows: return None
    z = np.array([r[v]['z'] for r in rows]); rs = np.array([r[v]['rank_scale'] for r in rows]); rss = np.array([r[v]['rank_same'] for r in rows])
    sg = np.array([r[v]['sign'] for r in rows]); rr = np.array([r[v]['rratio'] for r in rows], float)
    strong = np.abs(z) > 3
    return dict(n=len(rows), z3=np.mean(strong), r10=np.mean(rs <= 10), r20=np.mean(rs <= 20), ss10=np.mean(rss <= 10), ss20=np.mean(rss <= 20),
                hot=np.mean(strong & (sg > 0)), cold=np.mean(strong & (sg < 0)),
                rr=np.nanmedian(rr[strong]) if strong.any() else np.nan, medz=np.median(np.abs(z)))

def fmt(st):
    if st is None: return '| - ' * 10 + '|'
    return (f"| {st['n']} | {st['z3']:.2f} | {st['r10']:.2f} | {st['r20']:.2f} | {st['ss10']:.2f} | {st['ss20']:.2f} | "
            f"{st['hot']:.2f} | {st['cold']:.2f} | {st['rr']:.2f} | {st['medz']:.1f} |")

HDR = '| group | n | P(\\|z\\|>3) | rank_scale<=10 | rank_scale<=20 | rank_sign<=10 | rank_sign<=20 | hot&\\|z\\|>3 | cold&\\|z\\|>3 | med r/half (\\|z\\|>3) | med \\|z\\| |\n|' + '---|' * 11
out = []
out.append('Columns: rank_scale = rank of the target blob by |z| among ALL blobs of the frame (both signs) with radius within x2; '
           'rank_sign = rank among blobs of the frame of the same sign (any radius). Lab-geometry rows: rank among local extrema of |z| '
           'of the same fixed-radius contrast map. ctrl = same box moved to a random target-free place of the same frame (chance level).\n')
SES = ['morning', 'noon', 'afternoon']; CLS = ['ap_plastic', 'ap_metal', 'at_plastic', 'at_metal']
for v, title in VAR:
    out.append(f'\n### {v}: {title}\n'); out.append(HDR)
    for lab, sel in [('ALL', lambda r: True), ('found', lambda r: r['found']), ('MISSED', lambda r: not r['found'])]:
        rows = [r for r in R if sel(r)]; out.append(f'| {lab} ' + fmt(stats(rows, v)))
        cr = [dict(r, **{v: r['ctrl_' + v]}) for r in rows]; out.append(f'| {lab} ctrl ' + fmt(stats(cr, v)))
    for s in SES:
        for c in CLS:
            for lab, fl in [('found', True), ('missed', False)]:
                rows = [r for r in R if r['session'] == s and r['cls'] == c and r['found'] == fl]
                out.append(f'| {s} {c} {lab} ' + fmt(stats(rows, v)))
# compact comparison of the variants
out.append('\n### Variant comparison (all targets / missed / control at random places)\n')
out.append('| variant | all: \\|z\\|>3 | all: rank_scale<=10 | all: <=20 | missed: \\|z\\|>3 | missed: rank_scale<=10 | missed: <=20 | ctrl: \\|z\\|>3 | ctrl: rank_scale<=10 | ctrl: <=20 |\n|' + '---|' * 10)
for v, title in VAR:
    a = stats(R, v); m = stats([r for r in R if not r['found']], v); c = stats([dict(r, **{v: r['ctrl_' + v]}) for r in R], v)
    out.append(f"| {v} | {a['z3']:.3f} | {a['r10']:.3f} | {a['r20']:.3f} | {m['z3']:.3f} | {m['r10']:.3f} | {m['r20']:.3f} | {c['z3']:.3f} | {c['r10']:.3f} | {c['r20']:.3f} |")
# missed counts
mis = [r for r in R if not r['found']]
out.append(f'\n### Missed targets (n={len(mis)}): counts\n')
for v, title in VAR:
    rs = np.array([r[v]['rank_scale'] for r in mis]); rss = np.array([r[v]['rank_same'] for r in mis]); z = np.array([abs(r[v]['z']) for r in mis])
    crs = np.array([r['ctrl_' + v]['rank_scale'] for r in mis])
    out.append(f'- {v}: rank_scale<=10: {np.sum(rs<=10)}, <=20: {np.sum(rs<=20)}; rank_sign<=10: {np.sum(rss<=10)}, <=20: {np.sum(rss<=20)}; '
               f'|z|>3: {np.sum(z>3)}, |z|>5: {np.sum(z>5)}  (control at random places: rank_scale<=10 {np.sum(crs<=10)}, <=20 {np.sum(crs<=20)})')
    for c in CLS:
        mm = [r for r in mis if r['cls'] == c]
        if mm:
            rs = np.array([r[v]['rank_scale'] for r in mm]); out.append(f'    - {c}: n={len(mm)}, rank_scale<=10: {np.sum(rs<=10)}, <=20: {np.sum(rs<=20)}')
# radius ratio distribution for strong own-scale blobs
out.append('\n### Radius ratio r_blob / box half-size for targets with |z|>3 (s_own), quantiles 10/25/50/75/90\n')
for s in SES:
    for c in CLS:
        rr = np.array([r['s_own']['rratio'] for r in R if r['session'] == s and r['cls'] == c and abs(r['s_own']['z']) > 3])
        if len(rr): out.append(f'- {s} {c} (n={len(rr)}): ' + ' / '.join(f'{q:.2f}' for q in np.percentile(rr, [10, 25, 50, 75, 90])))
rr = np.array([r['s_own']['rratio'] for r in R if abs(r['s_own']['z']) > 3])
out.append(f'- ALL (n={len(rr)}): ' + ' / '.join(f'{q:.2f}' for q in np.percentile(rr, [10, 25, 50, 75, 90])) +
           f'; share >=1.5: {np.mean(rr>=1.5):.2f}; share >=2: {np.mean(rr>=2):.2f}')
txt = '\n'.join(out); open(f'{O}/tables.md', 'w').write(txt + '\n'); print(txt)
