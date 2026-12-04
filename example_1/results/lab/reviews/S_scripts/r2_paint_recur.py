"""Reply to RESPONSE_2: do painted strokes recur at the same detector position in different women?
For each of the 152 images: 8-connected components of mc_mask, centroid, area, in target region or not.
A stroke "recurs" if a stroke of ANOTHER woman, in an image of the same pixel size and shape (any view, any round),
has its centroid within TOL px at the same (row, col), or at the mirrored column (cols-1-col).
Control: the same test after displacing the other stroke by 50 px along the rows (chance coincidences).
Writes reviews/S_results/r2_paint_recur.md and r2_paint_recur.csv. Reads data/w01..w38 only."""
import json, csv, numpy as np
from scipy import ndimage as ndi
LAB = '/lab'; TOL = 4
S = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for view in ('CC', 'MLO'):
        for rnd in ('recent', 'prior'):
            m = json.load(open(f'{LAB}/data/{w}/{view}_{rnd}.json')); t = np.load(f'{LAB}/data/{w}/{view}_{rnd}_target.npz')
            lab, n = ndi.label(t['mc_mask'], structure=np.ones((3, 3), int))
            if n == 0: continue
            idx = np.arange(1, n+1); cen = ndi.center_of_mass(t['mc_mask'], lab, idx); area = ndi.sum(t['mc_mask'], lab, idx)
            for (r, c), a in zip(cen, area):
                S.append(dict(woman=w, view=view, rnd=rnd, row=r, col=c, area_mm2=a*m['pixel_size_mm']**2,
                              in_target=int(t['region_mask'][int(round(r)), int(round(c))]), px=m['pixel_size_mm'], rows=m['rows'], cols=m['cols']))
print('strokes', len(S))
key = lambda s: (s['px'], s['rows'], s['cols'])
G = {}
for s in S: G.setdefault(key(s), []).append(s)
for s in S: s.update(same=0, mirror=0, ctrl=0, partners='')
for k, L in G.items():
    R = np.array([s['row'] for s in L]); C = np.array([s['col'] for s in L]); Wn = np.array([s['woman'] for s in L])
    for j, s in enumerate(L):
        o = Wn != s['woman']
        dr = np.abs(R-s['row']) <= TOL
        same = o & dr & (np.abs(C-s['col']) <= TOL)
        s['same'] = int(same.any()); s['mirror'] = int((o & dr & (np.abs(k[2]-1-C-s['col']) <= TOL)).any())
        s['ctrl'] = int((o & ((np.abs(R+50-s['row']) <= TOL) | (np.abs(R-50-s['row']) <= TOL)) & (np.abs(C-s['col']) <= TOL)).any())
        s['partners'] = ' '.join(sorted({f"{L[q]['woman']}_{L[q]['view']}_{L[q]['rnd']}" for q in np.nonzero(same)[0]}))
with open(f'{LAB}/reviews/S_results/r2_paint_recur.csv', 'w', newline='') as fh:
    cw = csv.writer(fh); cw.writerow(['woman', 'view', 'rnd', 'row', 'col', 'area_mm2', 'in_target', 'px', 'same', 'mirror', 'ctrl', 'partners'])
    for s in S: cw.writerow([s['woman'], s['view'], s['rnd'], round(s['row'], 1), round(s['col'], 1), round(s['area_mm2'], 3), s['in_target'], s['px'], s['same'], s['mirror'], s['ctrl'], s['partners']])
out = ['# r2: painted strokes recurring at the same detector position in different women', '',
       f'Script: reviews/S_scripts/r2_paint_recur.py. Tolerance {TOL} px on the centroid; partner = a stroke of another woman in an image of the same pixel size and shape (any view, any exam). Control = the same test with the partner displaced by 50 px along the rows; each control uses two displacements, so it over-states chance about twofold.', '',
       f'All painted strokes: {len(S)}.', '', '| pixel mm, rows, cols | images with paint | strokes | recur same position | recur mirrored column | control |', '|---|---|---|---|---|---|']
for k, L in sorted(G.items()):
    out.append(f"| {k[0]}, {k[1]}, {k[2]} | {len({(s['woman'], s['view'], s['rnd']) for s in L})} | {len(L)} | {sum(s['same'] for s in L)} | {sum(s['mirror'] for s in L)} | {sum(s['ctrl'] for s in L)} |")
out += ['', '## Images with at least two recurring strokes', '', '| image | strokes | recurring | of these in a target region | area of recurring strokes mm2 (median, max) | columns (min-max) | recur also in |', '|---|---|---|---|---|---|---|']
I = {}
for s in S: I.setdefault((s['woman'], s['view'], s['rnd']), []).append(s)
tot = [0, 0]
for k, L in sorted(I.items()):
    r = [s for s in L if s['same']]
    if len(r) >= 2:
        ar = [s['area_mm2'] for s in r]; cs = [s['col'] for s in r]; tot[0] += len(r); tot[1] += sum(s['in_target'] for s in r)
        out.append(f"| {k[0]} {k[1]} {k[2]} | {len(L)} | {len(r)} | {sum(s['in_target'] for s in r)} | {np.median(ar):.2f}, {max(ar):.2f} | {min(cs):.0f}-{max(cs):.0f} | {' '.join(sorted({p for s in r for p in s['partners'].split()}))} |")
out += ['', f'Recurring strokes in these images: {tot[0]}, of which in a target region: {tot[1]}.', '',
        '## Recurring strokes inside target regions (all images)', '']
out += [f"- {s['woman']} {s['view']} {s['rnd']} ({s['row']:.0f}, {s['col']:.0f}) area {s['area_mm2']:.2f} mm2; partners {s['partners']}" for s in S if s['same'] and s['in_target']] or ['none']
open(f'{LAB}/reviews/S_results/r2_paint_recur.md', 'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
