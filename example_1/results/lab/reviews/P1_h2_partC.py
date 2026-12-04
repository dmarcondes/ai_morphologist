"""P1_h2 part C: view transfer for the four targets missed in one view and found in the other. The operator's answer
region that found the target in the found view gives d0 (column distance to the nipple) and e0 (Euclidean nipple
distance) of its centroid; in the missed view, the operator mc (all rows) within d0 +- 5/10/20 mm (resp. e0 +- ...) are
ranked by score and the rank of the best one inside the missed target region is reported, with and without the mc
closer than 6 mm to the breast edge. Writes /tmp/rp/h2/partC.md. Usage: python reviews/P1_h2_partC.py (lab root)."""
import numpy as np
from scipy import ndimage as ndi
from P1_h2_common import *

OUT = '/tmp/rp/h2'
CASES = [('w03', 'MLO_recent'), ('w09', 'CC_recent'), ('w11', 'MLO_recent'), ('w18', 'CC_recent')]
BANDS = (5.0, 10.0, 20.0); SKIN = 6.0


def finder(w, im):
    """operator answer regions of im that hit the target (overlap, or centroid within 2 mm of it)."""
    o = operator(w, im); g = geo(w, im); t, lab, n = target(w, im); rl = o['region_labels']; rs = o['region_scores']
    thr = float(o['region_threshold']); rm = lab > 0; dt = ndi.distance_transform_edt(~rm)*g['px']; out = []
    for k in range(1, len(rs)+1):
        if rs[k-1] < thr: continue
        ys, xs = np.nonzero(rl == k)
        if not len(ys): continue
        cy, cx = ys.mean(), xs.mean(); ov = int(rm[ys, xs].sum())
        cd = float(dt[int(round(cy)), int(round(cx))])
        out.append(dict(k=k, cy=cy, cx=cx, score=float(rs[k-1]), overlap=ov, cdist=cd, hit=ov > 0 or cd <= 2.0))
    return out


if __name__ == '__main__':
    L = ['# Part C: view transfer for the four missed targets', '',
         'd = column distance to the nipple, e = Euclidean nipple distance (mm), lab nipple estimate (temporal.nipple). '
         'd0/e0: centroid of the operator answer region that hits the target in the found view (overlap with the target region, '
         'or centroid within 2 mm). Missed view: all operator mc rows (any score). "in band" = |d - d0| <= b (or |e - e0| <= b). '
         'Rank = rank by score (1 = highest) among the in-band mc of the best-scoring mc lying inside the missed target region '
         '(region_mask at the rounded position). "skin-excl." = mc with distance to the breast edge < 6 mm removed '
         '(distance transform of the imitated detect.breast_mask, image-field borders not counted as edge).', '']
    for w, miss in CASES:
        found = 'CC_recent' if miss == 'MLO_recent' else 'MLO_recent'
        gf, gm = geo(w, found), geo(w, miss)
        regs = finder(w, found); hits = [r for r in regs if r['hit']]
        o = operator(w, miss); mc = np.asarray(o['mc'], float).reshape(-1, 3); thr = float(o['mc_threshold'])
        t, lab, n = target(w, miss)
        yy = np.clip(np.round(mc[:, 0]).astype(int), 0, lab.shape[0]-1); xx = np.clip(np.round(mc[:, 1]).astype(int), 0, lab.shape[1]-1)
        inside = lab[yy, xx] > 0
        cm = coords(gm, mc[:, 0], mc[:, 1]); sk = dskin(gm, mc[:, 0], mc[:, 1])
        pos = region_positions(w, miss); tgt = coords(gm, *pos[0][1])
        mreg = operator(w, miss)['region_scores']
        L += [f'## {w}: missed in {miss}, found in {found}', '',
              f'- answer regions in {found} (score >= threshold): ' + '; '.join(
                  f"#{r['k']} score {r['score']:.2f} centroid (y {r['cy']:.0f}, x {r['cx']:.0f}) overlap {r['overlap']} px, centroid-to-target {r['cdist']:.1f} mm, hit={r['hit']}" for r in regs),
              f'- answer regions in {miss}: {len(mreg)} (scores {", ".join(f"{s:.2f}" for s in mreg)})',
              f'- {miss}: {len(mc)} operator mc in the image, {int((mc[:, 2] >= thr).sum())} with score >= mc_threshold ({thr:.3f}); '
              f'{int(inside.sum())} inside the target region (max score {mc[inside, 2].max() if inside.any() else float("nan"):.2f}; '
              f'{int((inside & (mc[:, 2] >= thr)).sum())} >= thr; '
              f'{int((inside & (sk >= SKIN)).sum())} at >= 6 mm from the breast edge); '
              f'rank of the best in-target mc in the whole image: '
              f'{int((mc[:, 2] > mc[inside, 2].max()).sum())+1 if inside.any() else "-"} of {len(mc)}.',
              f'- missed target in {miss} (paint centroid): d = {float(tgt["d"]):.1f}, e = {float(tgt["e"]):.1f} mm, '
              f'distance to breast edge {float(dskin(gm, *pos[0][1])):.1f} mm', '']
        for h in hits:
            cf = coords(gf, h['cy'], h['cx']); d0, e0 = float(cf['d']), float(cf['e'])
            L += [f'Finder region #{h["k"]} in {found}: d0 = {d0:.1f} mm, e0 = {e0:.1f} mm '
                  f'(missed target: d - d0 = {float(tgt["d"])-d0:+.1f}, e - e0 = {float(tgt["e"])-e0:+.1f} mm).', '',
                  '| coordinate | band (mm) | mc in band | in band & in target | rank of best in-target (score) | in band, skin-excl. | in target, skin-excl. | rank skin-excl. (score) | in band, score >= thr |',
                  '|---|---|---|---|---|---|---|---|---|']
            for key, x0 in [('d', d0), ('e', e0)]:
                for b in BANDS:
                    inb = np.abs(cm[key]-x0) <= b
                    row = [key, f'+-{b:.0f}']
                    for mask in [inb, inb & (sk >= SKIN)]:
                        s = mc[mask, 2]; it = mask & inside
                        if it.any():
                            best = mc[it, 2].max(); rank = int((s > best).sum())+1
                            rr = f'{rank} ({best:.2f})'
                        else: rr = '- (none)'
                        row += [str(int(mask.sum())), str(int(it.sum())), rr]
                    row += [str(int((inb & (mc[:, 2] >= thr)).sum()))]
                    L.append('| ' + ' | '.join(row) + ' |')
            L += ['']
        if not hits: L += ['No answer region of the found view hits the target.', '']
    open(f'{OUT}/partC.md', 'w').write('\n'.join(L)+'\n')
    print('\n'.join(L))
