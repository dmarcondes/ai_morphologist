"""hole.py: where is the afternoon "hole" (run final_r1d answers F031-F034 in f0160-f0163, no box nearby) in the
afternoon layout, and is that ground point ever boxed?  Analysis only.  Writes work/r2/layout/out/hole.txt.
Run: python3 work/r2/layout/hole.py"""
import os
import sys
import csv
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = '/lab'
sys.path.insert(0, HERE)
import layout_tools as lt  # noqa: E402


def main():
    L = lt.load()
    E = [r for r in csv.DictReader(open(f'{LAB}/work/tables/errors_final3.tsv'), delimiter='\t') if r['id'] in ('F031', 'F032', 'F033', 'F034')]
    out = []
    pts = []
    for r in E:
        k = r['frame']; yx = (float(r['y']), float(r['x']))
        m = lt.to_map(k, [yx])[0]
        c = lt.classify_points(k, [yx])
        pts.append(m)
        out.append(f"{r['id']} {k} (y,x)=({yx[0]:.0f},{yx[1]:.0f}) registered={lt.registered(k)} map(x,y)=({m[0]:.2f},{m[1]:.2f}) AT; "
                   f"nearest site {lt.site_label(int(c['nearest'][0]))} at {c['dist_at'][0]:.2f} AT; frame AT {lt.frame_at_size(k):.1f}px")
    pts = np.array(pts); h = pts.mean(0)
    spread = np.abs((pts[:, 0] - h[0]) + 1j * (pts[:, 1] - h[1]))
    out.append(f'hole (mean of the 4, map coords x,y): ({h[0]:.2f}, {h[1]:.2f}) AT; spread of the 4 about the mean: max {spread.max():.2f} AT')
    S = lt.session_sites('afternoon')
    Z = np.array([L['sites'][q]['map_xy'] for q in S])
    d = np.hypot(Z[:, 0] - h[0], Z[:, 1] - h[1]); o = np.argsort(d)
    nn = L['nn_spacing']['afternoon']
    for j in o[:3]:
        q = S[j]; i = L['sites'][q]
        out.append(f"  site {i['label']} ({q}) {i['cls']} boxed in {i['n_boxed']} frames: distance {d[j]:.2f} AT = "
                   f"{d[j] / nn['all']:.2f} x median NN spacing (all sites, {nn['all']:.2f} AT) = "
                   f"{d[j] / nn['boxed>=2']:.2f} x (sites boxed >=2, {nn['boxed>=2']:.2f} AT)")
    zs = Z[:, 0] + 1j * Z[:, 1]
    out.append(f'layout extent: x {Z[:, 0].min():.1f}..{Z[:, 0].max():.1f}, y {Z[:, 1].min():.1f}..{Z[:, 1].max():.1f} AT '
               f'(hole is {"inside" if Z[:, 0].min() <= h[0] <= Z[:, 0].max() and Z[:, 1].min() <= h[1] <= Z[:, 1].max() else "outside"} the bounding box)')
    out.append('\nRegistered afternoon frames with the hole point in view (centre in frame):')
    out.append('frame\ty\tx\tframe_AT_px\tmargin_AT\tbox_within_0.5AT\tbox_containing(+2px)\tanswer_within_0.5AT(final_r1d)')
    P = np.load(f'{LAB}/work/runs/final_r1d/pred.npz')
    nv = nb = 0
    for k in lt.frames_of_session('afternoon', registered_only=True):
        y, x = lt.from_map(k, [h])[0]
        if not (-0.5 <= x <= L['W'] - 0.5 and -0.5 <= y <= L['H'] - 0.5):
            continue
        nv += 1
        f = L['frames'][k]; A = lt.frame_at_size(k); b = f['boxes']
        cy, cx = (b[:, 0] + b[:, 2]) / 2, (b[:, 1] + b[:, 3]) / 2
        near = np.hypot(cy - y, cx - x) <= 0.5 * A if len(b) else np.zeros(0, bool)
        cont = ((b[:, 0] - 2 <= y) & (y <= b[:, 2] + 2) & (b[:, 1] - 2 <= x) & (x <= b[:, 3] + 2)) if len(b) else np.zeros(0, bool)
        mines = P[k]; mines = mines[mines[:, 2] >= float(P[f'{k}_thr'])]
        ans = (np.hypot(mines[:, 0] - y, mines[:, 1] - x) <= 0.5 * A).any() if len(mines) else False
        nb += bool(near.any() or cont.any())
        marg = min(x + 0.5, L['W'] - 0.5 - x, y + 0.5, L['H'] - 0.5 - y) / A
        out.append(f'{k}\t{y:.0f}\t{x:.0f}\t{A:.1f}\t{marg:.2f}\t{int(near.sum())}\t{int(cont.sum())}\t{int(ans)}')
    out.append(f'in view in {nv} registered afternoon frames; a box at the point in {nb}.')
    txt = '\n'.join(out)
    open(f'{HERE}/out/hole.txt', 'w').write(txt + '\n')
    print(txt)


if __name__ == '__main__':
    main()
