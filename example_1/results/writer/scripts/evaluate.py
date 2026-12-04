"""Count the four kinds of error as PROBLEM.md counts them, on a directory of outputs <out>/<woman>/<image>.npz.

    python3 evaluate.py <out_dir> [--csv file] [--quiet]

Regions (recent images): an answer region (score >= region_threshold) is matched to the target region nearest its
centroid and finds it if the centroid lies inside it or within 2 mm of it; each target is found once, by the
highest-scoring answer region; the other answer regions found none. Women: at least one answer region on a recent image.
The four counts are printed separately and never added."""
import sys, os, glob, json
import numpy as np
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RECENT = ('CC_recent', 'MLO_recent')


def image_errors(lab, scores, thr, tmask, px):
    """returns (n_targets, n_missed, n_false, list of per answer region dict(k, cy, cx, score, hit))."""
    tl, nt = ndi.label(tmask, structure=np.ones((3, 3)))
    ans = []
    for k in range(1, len(scores)+1):
        if scores[k-1] < thr: continue
        m = lab == k
        if not m.any(): continue
        cy, cx = ndi.center_of_mass(m)
        ans.append(dict(k=k, cy=float(cy), cx=float(cx), score=float(scores[k-1]), hit=0))
    found = {}
    if nt:
        dist, (iy, ix) = ndi.distance_transform_edt(tl == 0, return_indices=True)
        for a in sorted(ans, key=lambda a: -a['score']):
            y = int(round(a['cy'])); x = int(round(a['cx']))
            y = min(max(y, 0), tl.shape[0]-1); x = min(max(x, 0), tl.shape[1]-1)
            t = int(tl[iy[y, x], ix[y, x]]); a['target'] = t; a['dist_mm'] = float(dist[y, x]*px)
            if dist[y, x]*px <= 2.0 and t not in found:
                found[t] = a['k']; a['hit'] = t
    return nt, nt-len(found), sum(1 for a in ans if not a['hit']), ans


def evaluate(out):
    rows = []
    for d in sorted(glob.glob(os.path.join(ROOT, 'data', 'w*'))):
        w = os.path.basename(d); r = dict(woman=w, targets=0, missed=0, false=0, answers=0, detail={})
        for n in RECENT:
            t = np.load(os.path.join(d, n+'_target.npz'))['region_mask']; px = json.load(open(os.path.join(d, n+'.json')))['pixel_size_mm']
            f = os.path.join(out, w, n+'.npz')
            if os.path.exists(f):
                z = np.load(f); lab, sc, thr = z['region_labels'], z['region_scores'], float(z['region_threshold'])
            else:
                lab, sc, thr = np.zeros(t.shape, np.int32), np.zeros(0), 0.0
            nt, miss, fa, ans = image_errors(lab, sc, thr, t, px)
            r['targets'] += nt; r['missed'] += miss; r['false'] += fa; r['answers'] += len(ans); r['detail'][n] = ans
        r['has'] = r['targets'] > 0; r['diagnosed'] = r['answers'] > 0
        r['woman_missed'] = r['has'] and not r['diagnosed']; r['woman_false'] = (not r['has']) and r['diagnosed']
        rows.append(r)
    return rows


def summary(rows):
    return {'women with a suspicious region left undiagnosed': sum(r['woman_missed'] for r in rows),
            'women without one diagnosed': sum(r['woman_false'] for r in rows),
            'target regions not found': sum(r['missed'] for r in rows),
            'answer regions that found none': sum(r['false'] for r in rows),
            'target regions': sum(r['targets'] for r in rows), 'women': len(rows)}


if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); rows = evaluate(out)
    if '--csv' in sys.argv:
        with open(sys.argv[sys.argv.index('--csv')+1], 'w') as f:
            f.write('woman,target_regions,target_regions_not_found,false_regions,has_suspicious_region,diagnosed,woman_missed,woman_false\n')
            for r in rows: f.write(f"{r['woman']},{r['targets']},{r['missed']},{r['false']},{r['has']},{r['diagnosed']},{r['woman_missed']},{r['woman_false']}\n")
    if '--quiet' not in sys.argv:
        for r in rows:
            if r['missed'] or r['false'] or r['woman_missed'] or r['woman_false']:
                print(r['woman'], 'targets', r['targets'], 'not found', r['missed'], 'false regions', r['false'],
                      'WOMAN MISSED' if r['woman_missed'] else '', 'WOMAN FALSE' if r['woman_false'] else '')
    for k, v in summary(rows).items(): print(f'{k}: {v}')
