"""E2_crops_eval.py -- independent evaluator (PROBLEM.md) on organiser_runs/round_2, error list with stable ids.

found = an answer point (score >= threshold) inside the box or within 2 px (Euclidean) of it; one-to-one;
answers served greedily by decreasing score; an answer that can find several free targets takes the one whose box
centre is nearest (tie-break; checked below that alternatives do not change totals).
Box [y0,x0,y1,x1] inclusive pixel indices; distance of point to box = Euclidean distance to the closed rectangle
[y0,y1]x[x0,x1] in pixel-centre coordinates (variant 'edge' = rectangle [y0-.5,y1+.5]x[x0-.5,x1+.5] also counted).

Writes reviews/E2_crops_errors.tsv and reviews/E2_crops_found.tsv (found targets, for controls); prints totals.
usage: python3 -I reviews/E2_crops_eval.py
"""
import sys, os, json, pickle, csv
import numpy as np

sys.dont_write_bytecode = True
LAB = '/lab'
RUN = f'{LAB}/organiser_runs/round_2'
TOL = 2.0


def dist_to_boxes(y, x, boxes, pad=0.0):
    b = boxes.astype(float)
    dy = np.maximum.reduce([b[:, 0] - pad - y, np.zeros(len(b)), y - b[:, 2] - pad])
    dx = np.maximum.reduce([b[:, 1] - pad - x, np.zeros(len(b)), x - b[:, 3] - pad])
    return np.hypot(dy, dx)


def match(mines, boxes, pad=0.0, tie='centre', metric='euclid'):
    """mines (n,3) kept. returns assign (per mine: box idx or -1), taken (per box: mine idx or -1)."""
    assign = -np.ones(len(mines), int); taken = -np.ones(len(boxes), int)
    if len(boxes) == 0:
        return assign, taken
    cy = (boxes[:, 0] + boxes[:, 2]) / 2; cx = (boxes[:, 1] + boxes[:, 3]) / 2
    for i in np.argsort(-mines[:, 2], kind='stable'):
        y, x = mines[i, :2]
        if metric == 'euclid':
            d = dist_to_boxes(y, x, boxes, pad)
        else:  # chebyshev (square tolerance, as work/lib/evalmines.py)
            b = boxes.astype(float)
            d = np.maximum(np.maximum.reduce([b[:, 0] - pad - y, np.zeros(len(b)), y - b[:, 2] - pad]),
                           np.maximum.reduce([b[:, 1] - pad - x, np.zeros(len(b)), x - b[:, 3] - pad]))
        ok = (d <= TOL + 1e-9) & (taken < 0)
        if ok.any():
            c = np.where(ok)[0]
            if tie == 'centre':
                j = c[np.argmin((cy[c] - y) ** 2 + (cx[c] - x) ** 2)]
            elif tie == 'first':
                j = c[0]
            else:  # 'dist' then centre
                j = c[np.lexsort(((cy[c] - y) ** 2 + (cx[c] - x) ** 2, d[c]))[0]]
            assign[i] = j; taken[j] = i
    return assign, taken


def load_frame(fid):
    t = np.load(f'{LAB}/data/{fid}/frame_target.npz')
    o = np.load(f'{RUN}/outputs/{fid}.npz')
    meta = json.load(open(f'{LAB}/data/{fid}/frame.json'))
    return t['boxes'].astype(int).reshape(-1, 4), np.array([str(c) for c in t['classes']]), \
        np.asarray(o['mines'], float).reshape(-1, 3), float(o['threshold']), meta


def main():
    fids = sorted(os.listdir(f'{LAB}/data'))
    # lab layout (read-only): box -> site
    L = pickle.load(open(f'{LAB}/work/r2/layout/layouts.pkl', 'rb'))
    # lab answers account
    acc = list(csv.DictReader(open(f'{LAB}/work/r2/tables/account_final_r2_answers.tsv'), delimiter='\t'))
    objs = list(csv.DictReader(open(f'{LAB}/work/r2/tables/account_final_r2_objects.tsv'), delimiter='\t'))
    obj_missed = {}
    for o in objs:
        for f in o['missed_frames'].split():
            obj_missed.setdefault((f, int(o['site'])), 0)
            obj_missed[(f, int(o['site']))] += 1
    variants = {}
    miss, fals, found = [], [], []
    odd = []
    for fid in fids:
        boxes, cls, mines, thr, meta = load_frame(fid)
        sess = meta['time_of_day']
        if not np.all(np.isfinite(mines)):
            odd.append(f'{fid}: non-finite values in mines')
        kept = mines[mines[:, 2] >= thr]
        for v, kw in {'euclid_centre': {}, 'euclid_edge': dict(pad=0.5), 'euclid_first': dict(tie='first'),
                      'euclid_dist': dict(tie='dist'), 'cheb_centre': dict(metric='cheb')}.items():
            a, tk = match(kept, boxes, **kw)
            ap = np.char.startswith(cls, 'ap') if len(cls) else np.zeros(0, bool)
            e = variants.setdefault(v, np.zeros(3, int))
            e += [int(((tk < 0) & ap).sum()), int(((tk < 0) & ~ap).sum()), int((a < 0).sum())]
        a, tk = match(kept, boxes)
        fr = L['frames'].get(fid)
        bsites = fr['box_sites'] if fr is not None else -np.ones(len(boxes), int)
        if fr is not None and len(fr['boxes']) != len(boxes):
            odd.append(f'{fid}: layout has {len(fr["boxes"])} boxes, target has {len(boxes)}')
        elif fr is not None and not np.array_equal(np.asarray(fr['boxes']).reshape(-1, 4), boxes):
            odd.append(f'{fid}: layout boxes differ from target boxes')
        h = boxes[:, 2] - boxes[:, 0] + 1; w = boxes[:, 3] - boxes[:, 1] + 1
        for j in range(len(boxes)):
            row = dict(frame=fid, session=sess, box=j, y0=boxes[j, 0], x0=boxes[j, 1], y1=boxes[j, 2], x1=boxes[j, 3],
                       cls=cls[j], h=h[j], w=w[j], half=np.sqrt(h[j] * w[j]) / 2, site=int(bsites[j]),
                       site_label=L['sites'][int(bsites[j])]['label'] if bsites[j] >= 0 else '')
            if tk[j] < 0:
                d = dist_to_boxes(0, 0, boxes[j:j + 1])  # placeholder
                dd = np.array([dist_to_boxes(m[0], m[1], boxes[j:j + 1])[0] for m in mines]) if len(mines) else np.zeros(0)
                cand = np.where(dd <= TOL + 1e-9)[0]
                if len(cand):
                    b = cand[np.argmax(mines[cand, 2])]
                    row.update(best_y=mines[b, 0], best_x=mines[b, 1], best_score=mines[b, 2], n_cand=len(cand))
                    # was the best >= thr? then it was taken by another target
                    if mines[b, 2] >= thr:
                        ki = np.where((kept[:, 0] == mines[b, 0]) & (kept[:, 1] == mines[b, 1]) & (kept[:, 2] == mines[b, 2]))[0]
                        row['best_taken_by_box'] = int(a[ki[0]]) if len(ki) else -9
                else:
                    row.update(best_y='', best_x='', best_score='', n_cand=0)
                row['lab_site_missed_in_frame'] = obj_missed.get((fid, int(bsites[j])), 0) if bsites[j] >= 0 else ''
                miss.append(row)
            else:
                m = kept[tk[j]]
                row.update(ans_y=m[0], ans_x=m[1], ans_score=m[2])
                found.append(row)
        for i in np.where(a < 0)[0]:
            y, x, s = kept[i]
            dn = dist_to_boxes(y, x, boxes).min() if len(boxes) else np.inf
            nb = int(np.argmin(dist_to_boxes(y, x, boxes))) if len(boxes) else -1
            row = dict(frame=fid, session=sess, y=y, x=x, score=s, dist_nearest_box=dn, nearest_box=nb,
                       nearest_box_cls=cls[nb] if nb >= 0 else '',
                       nearest_box_taken=int(tk[nb] >= 0) if nb >= 0 else '')
            m = [r for r in acc if r['frame'] == fid and abs(float(r['y']) - y) < 1e-3 and abs(float(r['x']) - x) < 1e-3]
            if len(m) == 1:
                r = m[0]
                row.update(lab_category=r['category'], lab_site=r['site'], lab_site_label=r['site_label'],
                           lab_nearest_label=r['nearest_label'], lab_dist_at=r['dist_at'], lab_site_class=r['site_class'],
                           on_unboxed_site='yes' if r['category'].startswith('a_unboxed') else 'no', lab_matched=1)
            else:
                row.update(lab_matched=len(m))
            fals.append(row)
    # stable ids
    for k, r in enumerate(miss):
        r['id'] = f'M{k + 1:03d}'
    for k, r in enumerate(fals):
        r['id'] = f'F{k + 1:03d}'
    ap = sum(r['cls'].startswith('ap') for r in miss); at = len(miss) - ap
    print('totals (euclid, centre tie-break): AP missed', ap, 'AT missed', at, 'false', len(fals))
    for v, e in variants.items():
        print('variant', v, e.tolist())
    # account rows not matched
    used = {(r['frame'], round(r['y'], 3), round(r['x'], 3)) for r in fals}
    unm = [r for r in acc if (r['frame'], round(float(r['y']), 3), round(float(r['x']), 3)) not in used]
    print('lab answer rows', len(acc), 'matched', sum(r.get('lab_matched') == 1 for r in fals), 'lab rows unmatched', len(unm))
    for r in unm:
        print('  unmatched lab row', r['frame'], r['y'], r['x'], r['score'], r['category'])
    # misses vs objects table
    n_site = sum(r['site'] >= 0 for r in miss)
    cnt = {}
    for r in miss:
        if r['site'] >= 0:
            cnt[(r['frame'], r['site'])] = cnt.get((r['frame'], r['site']), 0) + 1
    agree = sum(1 for k, v in cnt.items() if obj_missed.get(k) == v)
    print('misses with a site', n_site, 'of', len(miss), '; (frame,site) cells agreeing with objects tsv', agree, 'of', len(cnt),
          '; objects-tsv cells', len(obj_missed))
    for k in obj_missed:
        if k not in cnt:
            print('  objects tsv cell not among my misses', k)
    for o in odd:
        print('ODD', o)
    # write
    mk = ['id', 'frame', 'session', 'box', 'cls', 'y0', 'x0', 'y1', 'x1', 'h', 'w', 'half', 'best_y', 'best_x',
          'best_score', 'n_cand', 'best_taken_by_box', 'site', 'site_label', 'lab_site_missed_in_frame']
    fk = ['id', 'frame', 'session', 'y', 'x', 'score', 'dist_nearest_box', 'nearest_box', 'nearest_box_cls',
          'nearest_box_taken', 'lab_matched', 'lab_category', 'on_unboxed_site', 'lab_site', 'lab_site_label',
          'lab_nearest_label', 'lab_dist_at', 'lab_site_class']

    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return f'{v:.3f}' if np.isfinite(v) else 'inf'
        return str(v)
    with open(f'{LAB}/reviews/E2_crops_errors.tsv', 'w') as fh:
        fh.write('# misses (kind=miss); half = sqrt(h*w)/2 with inclusive h,w; best_* = highest-scoring answer of any '
                 'score within box+2px; best_taken_by_box = index of the box that answer found instead (if >= thr); '
                 'site = lab layout site of the box (work/r2/layout/layouts.pkl box_sites, -1 none)\n')
        fh.write('kind\t' + '\t'.join(mk) + '\n')
        for r in miss:
            fh.write('miss\t' + '\t'.join(fmt(r.get(k, '')) for k in mk) + '\n')
        fh.write('# false answers (kind=false); dist_nearest_box = Euclidean px to nearest box of the frame; lab_* from '
                 'work/r2/tables/account_final_r2_answers.tsv joined on frame,y,x\n')
        fh.write('kind\t' + '\t'.join(fk) + '\n')
        for r in fals:
            fh.write('false\t' + '\t'.join(fmt(r.get(k, '')) for k in fk) + '\n')
    fk2 = ['frame', 'session', 'box', 'cls', 'y0', 'x0', 'y1', 'x1', 'h', 'w', 'half', 'ans_y', 'ans_x', 'ans_score', 'site']
    with open(f'{LAB}/reviews/E2_crops_found.tsv', 'w') as fh:
        fh.write('\t'.join(fk2) + '\n')
        for r in found:
            fh.write('\t'.join(fmt(r.get(k, '')) for k in fk2) + '\n')


if __name__ == '__main__':
    main()
