"""E3_crops_eval.py -- independent evaluation (PROBLEM.md) of organiser_runs/round_3, error list with stable ids,
joins with the lab's account (work/r3) and with round 2's reviewer ids (reviews/E2_crops_errors.tsv).

found = an answer point (score >= threshold) inside the box or within 2 px (Euclidean, pixel-centre coordinates,
box = closed rectangle [y0,y1]x[x0,x1]) of it; one-to-one; answers served by decreasing score; an answer that can
find several free targets takes the one with the nearest box centre. Variants (edge = rectangle grown by 0.5 px,
Chebyshev = square tolerance as work/lib/evalmines.py, first-box tie-break) are counted too.

Writes reviews/E3_crops_errors.tsv (sections: miss, false, e2) and /tmp/revE3/crops/found.tsv, eval.json.
usage: python3 -I reviews/E3_crops_eval.py
"""
import sys, os, json, pickle, csv
import numpy as np

sys.dont_write_bytecode = True
LAB = '/lab'
RUN = f'{LAB}/organiser_runs/round_3'
TMP = '/tmp/revE3/crops'
TOL = 2.0
H, W = 512, 640


def dist_to_boxes(y, x, boxes, pad=0.0, metric='euclid'):
    b = np.asarray(boxes, float).reshape(-1, 4)
    dy = np.maximum.reduce([b[:, 0] - pad - y, np.zeros(len(b)), y - b[:, 2] - pad])
    dx = np.maximum.reduce([b[:, 1] - pad - x, np.zeros(len(b)), x - b[:, 3] - pad])
    return np.hypot(dy, dx) if metric == 'euclid' else np.maximum(dy, dx)


def match(mines, boxes, pad=0.0, tie='centre', metric='euclid'):
    assign = -np.ones(len(mines), int); taken = -np.ones(len(boxes), int)
    if len(boxes) == 0:
        return assign, taken
    cy = (boxes[:, 0] + boxes[:, 2]) / 2; cx = (boxes[:, 1] + boxes[:, 3]) / 2
    for i in np.argsort(-mines[:, 2], kind='stable'):
        y, x = mines[i, :2]
        d = dist_to_boxes(y, x, boxes, pad, metric)
        ok = (d <= TOL + 1e-9) & (taken < 0)
        if ok.any():
            c = np.where(ok)[0]
            j = c[np.argmin((cy[c] - y) ** 2 + (cx[c] - x) ** 2)] if tie == 'centre' else c[0]
            assign[i] = j; taken[j] = i
    return assign, taken


def read_e2():
    rows = [l.rstrip('\n').split('\t') for l in open(f'{LAB}/reviews/E2_crops_errors.tsv') if not l.startswith('#')]
    h = [i for i, r in enumerate(rows) if r[0] == 'kind']
    M = [dict(zip(rows[h[0]], r)) for r in rows[h[0] + 1:h[1]]]
    F = [dict(zip(rows[h[1]], r)) for r in rows[h[1] + 1:]]
    return M, F


def fmt(v):
    if isinstance(v, (float, np.floating)):
        return f'{v:.3f}' if np.isfinite(v) else 'inf'
    return str(v)


def main():
    os.makedirs(TMP, exist_ok=True)
    fids = [f'f{k:04d}' for k in range(1, 218)]
    L = pickle.load(open(f'{LAB}/work/r3/layout/layouts.pkl', 'rb'))
    acc = list(csv.DictReader(open(f'{LAB}/work/r3/tables/account_final_r3_answers.tsv'), delimiter='\t'))
    objs = list(csv.DictReader(open(f'{LAB}/work/r3/tables/account_final_r3_objects.tsv'), delimiter='\t'))
    obj_missed = {}  # (frame, site label) -> times listed as missed
    for o in objs:
        for f in o['missed_frames'].split():
            obj_missed[(f, o['label'])] = obj_missed.get((f, o['label']), 0) + 1
    summ = json.load(open(f'{RUN}/summary.json'))
    E2M, E2F = read_e2()
    variants = {}
    miss, fals, found, odd = [], [], [], []
    per_frame = {}
    cur = {}  # fid -> dict(boxes, taken, mines, thr, kept, assign)
    n_ans = 0
    for fid in fids:
        t = np.load(f'{LAB}/data/{fid}/frame_target.npz')
        boxes = t['boxes'].astype(int).reshape(-1, 4); cls = np.array([str(c) for c in t['classes']])
        o = np.load(f'{RUN}/outputs/{fid}.npz')
        mines = np.asarray(o['mines'], float).reshape(-1, 3); thr = float(o['threshold'])
        sess = json.load(open(f'{LAB}/data/{fid}/frame.json'))['time_of_day']
        if not np.all(np.isfinite(mines)):
            odd.append(f'{fid}: non-finite values in mines')
        kept = mines[mines[:, 2] >= thr]; n_ans += len(kept)
        ap = np.char.startswith(cls, 'ap') if len(cls) else np.zeros(0, bool)
        for v, kw in {'euclid_centre': {}, 'euclid_edge': dict(pad=0.5), 'euclid_first': dict(tie='first'),
                      'cheb_centre': dict(metric='cheb')}.items():
            a, tk = match(kept, boxes, **kw)
            e = variants.setdefault(v, np.zeros(3, int))
            e += [int(((tk < 0) & ap).sum()), int(((tk < 0) & ~ap).sum()), int((a < 0).sum())]
        a, tk = match(kept, boxes)
        per_frame[fid] = [int(((tk < 0) & ap).sum()), int(((tk < 0) & ~ap).sum()), int((a < 0).sum())]
        cur[fid] = dict(boxes=boxes, taken=tk, kept=kept, assign=a, mines=mines, thr=thr)
        fr = L['frames'][fid]
        if not np.array_equal(np.asarray(fr['boxes']).reshape(-1, 4), boxes):
            odd.append(f'{fid}: layout boxes differ from target boxes')
        bsites = np.asarray(fr['box_sites']); bflag = np.asarray(fr.get('box_flag', [''] * len(boxes)))
        h = boxes[:, 2] - boxes[:, 0] + 1; w = boxes[:, 3] - boxes[:, 1] + 1
        for j in range(len(boxes)):
            sl = L['sites'][int(bsites[j])]['label'] if bsites[j] >= 0 else ''
            flag = str(bflag[j]) if fr['registered'] else 'unregistered'
            row = dict(frame=fid, session=sess, box=j, cls=cls[j], y0=boxes[j, 0], x0=boxes[j, 1], y1=boxes[j, 2],
                       x1=boxes[j, 3], h=h[j], w=w[j], half=np.sqrt(h[j] * w[j]) / 2, site=int(bsites[j]),
                       site_label=sl, site_flag=flag,
                       dist_frame_border=int(min(boxes[j, 0], boxes[j, 1], H - 1 - boxes[j, 2], W - 1 - boxes[j, 3])))
            row['touches_border'] = int(row['dist_frame_border'] <= 0)
            if tk[j] < 0:
                dd = np.array([dist_to_boxes(m[0], m[1], boxes[j:j + 1])[0] for m in mines]) if len(mines) else np.zeros(0)
                cand = np.where(dd <= TOL + 1e-9)[0]
                # answers whose distance to the box's border line (perimeter) is <= 2 px
                if len(mines):
                    b = boxes[j].astype(float)
                    inside = (mines[:, 0] >= b[0]) & (mines[:, 0] <= b[2]) & (mines[:, 1] >= b[1]) & (mines[:, 1] <= b[3])
                    din = np.minimum.reduce([mines[:, 0] - b[0], b[2] - mines[:, 0], mines[:, 1] - b[1], b[3] - mines[:, 1]])
                    dper = np.where(inside, din, dd)
                    row['n_near_border_line'] = int((dper <= TOL + 1e-9).sum())
                else:
                    row['n_near_border_line'] = 0
                row['n_cand'] = len(cand); row['n_cand_thr'] = int((mines[cand, 2] >= thr).sum()) if len(cand) else 0
                if len(cand):
                    bi = cand[np.argmax(mines[cand, 2])]
                    row.update(best_y=mines[bi, 0], best_x=mines[bi, 1], best_score=mines[bi, 2])
                    if mines[bi, 2] >= thr:
                        ki = np.where((kept[:, 0] == mines[bi, 0]) & (kept[:, 1] == mines[bi, 1]) & (kept[:, 2] == mines[bi, 2]))[0]
                        row['best_taken_by_box'] = int(a[ki[0]]) if len(ki) else -9
                # lab's pseudo-rows for boxes without a site: <session>:NO_SITE (unregistered frame), :SLIP (slip box)
                row['lab_label'] = sl if sl else f"{sess}:{'SLIP' if flag == 'slip' else 'NO_SITE' if flag == 'unregistered' else 'UNMATCHED'}"
                row['lab_site_missed_in_frame'] = obj_missed.get((fid, row['lab_label']), 0)
                miss.append(row)
            else:
                m = kept[tk[j]]
                row.update(ans_y=m[0], ans_x=m[1], ans_score=m[2])
                found.append(row)
        for i in np.where(a < 0)[0]:
            y, x, s = kept[i]
            if len(boxes):
                db = dist_to_boxes(y, x, boxes); nb = int(np.argmin(db)); dn = db[nb]
            else:
                nb, dn = -1, np.inf
            row = dict(frame=fid, session=sess, y=y, x=x, score=s, dist_nearest_box=dn, nearest_box=nb,
                       nearest_box_cls=cls[nb] if nb >= 0 else '',
                       nearest_box_missed=int(tk[nb] < 0) if nb >= 0 else '',
                       dist_frame_border=float(min(y, x, H - 1 - y, W - 1 - x)))
            m = [r for r in acc if r['frame'] == fid and abs(float(r['y']) - y) < 1e-3 and abs(float(r['x']) - x) < 1e-3]
            row['lab_matched'] = len(m)
            if len(m) == 1:
                r = m[0]
                row.update(lab_category=r['category'], lab_site=r['site'], lab_site_label=r['site_label'],
                           lab_nearest_label=r['nearest_label'], lab_dist_at=r['dist_at'], lab_site_class=r['site_class'])
            fals.append(row)
    for k, r in enumerate(miss):
        r['id'] = f'M{k + 1:03d}'
    for k, r in enumerate(fals):
        r['id'] = f'F{k + 1:03d}'
    # nearest box of a false answer: id of that miss
    mid = {(r['frame'], r['box']): r['id'] for r in miss}
    for r in fals:
        r['nearest_box_miss_id'] = mid.get((r['frame'], r['nearest_box']), '')
    # ---- join with round 2 (E2)
    e2m_by = {(r['frame'], int(r['box'])): r for r in E2M}
    for r in miss:
        e = e2m_by.get((r['frame'], r['box']))
        if e is not None and all(int(e[k]) == r[k] for k in ('y0', 'x0', 'y1', 'x1')):
            r['e2_id'] = e['id']
        else:
            r['e2_id'] = ''
    e2f_used = set()
    for r in fals:
        c = [(np.hypot(float(e['y']) - r['y'], float(e['x']) - r['x']), e['id']) for e in E2F if e['frame'] == r['frame']]
        c = [q for q in c if q[0] <= 3.0 + 1e-9]
        if c:
            d, i = min(c); r['e2_id'] = i; r['e2_dist'] = d; e2f_used.add(i)
        else:
            r['e2_id'] = ''
    if len(set(r['e2_id'] for r in fals if r['e2_id'])) != sum(1 for r in fals if r['e2_id']):
        odd.append('an E2 false answer joined to more than one E3 false answer')
    e2rows = []
    m_by_box = {(r['frame'], r['box']): r for r in miss}
    for e in E2M:
        fid, j = e['frame'], int(e['box']); C = cur[fid]
        r = m_by_box.get((fid, j))
        row = dict(e2_id=e['id'], e2_kind='miss', frame=fid, session=e['session'], cls=e['cls'],
                   e2_best_score=e['best_score'])
        if r is not None:
            row.update(still_error=1, e3_id=r['id'], now='missed', now_score=r.get('best_score', ''))
        else:
            mi = C['taken'][j]; m = C['kept'][mi]
            row.update(still_error=0, e3_id='', now='found', now_score=m[2])
        e2rows.append(row)
    for e in E2F:
        fid = e['frame']; C = cur[fid]; y, x = float(e['y']), float(e['x'])
        row = dict(e2_id=e['id'], e2_kind='false', frame=fid, session=e['session'], cls='', e2_best_score=e['score'])
        js = [r for r in fals if r.get('e2_id') == e['id']]
        if js:
            row.update(still_error=1, e3_id=js[0]['id'], now='false', now_score=js[0]['score'])
        else:
            M = C['mines']
            d = np.hypot(M[:, 0] - y, M[:, 1] - x) if len(M) else np.zeros(0)
            near = np.where(d <= 3.0 + 1e-9)[0]
            # any other false answer of E3 in the same frame within 3 px (taken by another E2 id)?
            fa3 = [r for r in fals if r['frame'] == fid and np.hypot(r['y'] - y, r['x'] - x) <= 3.0 + 1e-9]
            if fa3:
                row.update(still_error=1, e3_id=fa3[0]['id'], now='false(shared)', now_score=fa3[0]['score'])
            elif len(near) == 0:
                row.update(still_error=0, e3_id='', now='no answer within 3px', now_score='')
            else:
                k = near[np.argmax(M[near, 2])]
                if M[k, 2] >= C['thr']:
                    row.update(still_error=0, e3_id='', now='answer within 3px finds a box', now_score=M[k, 2])
                else:
                    row.update(still_error=0, e3_id='', now='answer within 3px below threshold', now_score=M[k, 2])
        e2rows.append(row)
    # ---- checks
    ap = sum(r['cls'].startswith('ap') for r in miss); at = len(miss) - ap
    se = summ['errors (three kinds, never added together)']
    mine = {'anti-personnel mines not found': ap, 'anti-tank mines not found': at,
            'answer points that found no mine': len(fals)}
    print('totals (euclid, centre tie-break): AP missed', ap, 'AT missed', at, 'false', len(fals), 'answers kept', n_ans)
    print('summary.json:', se, 'answer_points', summ['answer_points'])
    print('MATCH summary.json:', all(mine[k] == se[k] for k in se) and n_ans == summ['answer_points'])
    for v, e in variants.items():
        print('variant', v, e.tolist())
    ebf = list(csv.DictReader(open(f'{RUN}/errors_by_frame.csv')))
    bad = [r['frame'] for r in ebf if [int(r['ap_missed']), int(r['at_missed']), int(r['false_mines'])] != per_frame[r['frame']]]
    print('frames disagreeing with errors_by_frame.csv:', bad)
    used = {(r['frame'], round(r['y'], 3), round(r['x'], 3)) for r in fals}
    unm = [r for r in acc if (r['frame'], round(float(r['y']), 3), round(float(r['x']), 3)) not in used]
    print('lab answer rows', len(acc), 'joined', sum(r['lab_matched'] == 1 for r in fals), 'lab rows not joined', len(unm))
    for r in unm:
        print('  lab row not joined', r['frame'], r['y'], r['x'], r['score'], r['category'])
    cnt = {}
    for r in miss:
        cnt[(r['frame'], r['lab_label'])] = cnt.get((r['frame'], r['lab_label']), 0) + 1
    agree = sum(1 for k, v in cnt.items() if obj_missed.get(k) == v)
    for k, v in cnt.items():
        if obj_missed.get(k) != v:
            print("  cell disagreeing (frame,label): mine", k, v, "lab objects tsv", obj_missed.get(k))
    print('misses with a site', sum(1 for r in miss if r['site_label']), 'of', len(miss),
          '; (frame,site) cells agreeing with lab objects tsv', agree, 'of', len(cnt),
          '; objects tsv cells', len(obj_missed))
    # pseudo-rows list each frame once (set); compare their n_missed instead
    nmiss_lab = {o['label']: int(o['n_missed']) for o in objs}
    for lab_l in sorted({r['lab_label'] for r in miss if not r['site_label']}):
        print('  pseudo-row', lab_l, 'n_missed lab', nmiss_lab.get(lab_l), 'mine', sum(r['lab_label'] == lab_l for r in miss))
    print('per-label n_missed equal for all labels:',
          all(nmiss_lab.get(l, 0) == sum(r['lab_label'] == l for r in miss) for l in set(nmiss_lab) | {r['lab_label'] for r in miss}))
    for k in obj_missed:
        if k not in cnt:
            print('  objects tsv cell not among my misses', k, obj_missed[k])
    print('misses persisting from E2', sum(1 for r in miss if r['e2_id']), 'new', sum(1 for r in miss if not r['e2_id']))
    print('false persisting from E2', sum(1 for r in fals if r['e2_id']), 'new', sum(1 for r in fals if not r['e2_id']))
    print('E2 misses still error', sum(r['still_error'] for r in e2rows if r['e2_kind'] == 'miss'), 'of', len(E2M))
    print('E2 false still error', sum(r['still_error'] for r in e2rows if r['e2_kind'] == 'false'), 'of', len(E2F))
    for o in odd:
        print('ODD', o)
    # ---- write
    mk = ['id', 'frame', 'session', 'box', 'cls', 'y0', 'x0', 'y1', 'x1', 'h', 'w', 'half', 'dist_frame_border',
          'touches_border', 'best_y', 'best_x', 'best_score', 'n_cand', 'n_cand_thr', 'n_near_border_line',
          'best_taken_by_box', 'site', 'site_label', 'site_flag', 'lab_label', 'lab_site_missed_in_frame', 'e2_id']
    fk = ['id', 'frame', 'session', 'y', 'x', 'score', 'dist_nearest_box', 'nearest_box', 'nearest_box_cls',
          'nearest_box_missed', 'nearest_box_miss_id', 'dist_frame_border', 'lab_matched', 'lab_category', 'lab_site',
          'lab_site_label', 'lab_nearest_label', 'lab_dist_at', 'lab_site_class', 'e2_id', 'e2_dist']
    ek = ['e2_id', 'e2_kind', 'frame', 'session', 'cls', 'e2_best_score', 'still_error', 'e3_id', 'now', 'now_score']
    with open(f'{LAB}/reviews/E3_crops_errors.tsv', 'w') as fh:
        fh.write('# organiser_runs/round_3 at the operator threshold; written by reviews/E3_crops_eval.py\n')
        fh.write('# misses (kind=miss): half = sqrt(h*w)/2 (inclusive h,w); dist_frame_border = px from box to frame '
                 'edge (0 = touches); best_* = highest-scoring answer of ANY score inside box+2px (Euclidean); '
                 'n_cand = answers (any score) inside box+2px; n_cand_thr = of them >= threshold; n_near_border_line = '
                 'answers (any score) within 2 px of the box outline; best_taken_by_box = box that answer found instead; '
                 'site/site_label/site_flag = work/r3/layout/layouts.pkl box_sites/box_flag; lab_label = site label or the lab pseudo-row <session>:NO_SITE/SLIP; lab_site_missed_in_frame = '
                 'times the frame is listed under that label in work/r3/tables/account_final_r3_objects.tsv missed_frames; '
                 'e2_id = same frame and same box in reviews/E2_crops_errors.tsv\n')
        fh.write('kind\t' + '\t'.join(mk) + '\n')
        for r in miss:
            fh.write('miss\t' + '\t'.join(fmt(r.get(k, '')) for k in mk) + '\n')
        fh.write('# answers on no box (kind=false): dist_nearest_box = Euclidean px to the nearest box of the frame; '
                 'nearest_box_missed = 1 if that box is missed; dist_frame_border = px to frame edge; lab_* = '
                 'work/r3/tables/account_final_r3_answers.tsv joined on frame,y,x; e2_id = E2 false answer of the same '
                 'frame within 3 px (nearest), e2_dist its distance\n')
        fh.write('kind\t' + '\t'.join(fk) + '\n')
        for r in fals:
            fh.write('false\t' + '\t'.join(fmt(r.get(k, '')) for k in fk) + '\n')
        fh.write('# round-2 errors (kind=e2): still_error = 1 if the same error exists now (miss: same box missed; '
                 'false: an E3 false answer within 3 px), e3_id; now = what is there now; now_score = score of the '
                 'answer now finding the box / of the best answer within 3 px\n')
        fh.write('kind\t' + '\t'.join(ek) + '\n')
        for r in e2rows:
            fh.write('e2\t' + '\t'.join(fmt(r.get(k, '')) for k in ek) + '\n')
    fk2 = ['frame', 'session', 'box', 'cls', 'y0', 'x0', 'y1', 'x1', 'h', 'w', 'half', 'ans_y', 'ans_x', 'ans_score', 'site_label']
    with open(f'{TMP}/found.tsv', 'w') as fh:
        fh.write('\t'.join(fk2) + '\n')
        for r in found:
            fh.write('\t'.join(fmt(r.get(k, '')) for k in fk2) + '\n')
    json.dump(dict(ap=ap, at=at, fa=len(fals), n_ans=n_ans, summary=se, summary_answer_points=summ['answer_points'],
                   variants={k: v.tolist() for k, v in variants.items()}, frames_disagree=bad, odd=odd,
                   lab_rows=len(acc), lab_joined=sum(r['lab_matched'] == 1 for r in fals), lab_unjoined=len(unm)),
              open(f'{TMP}/eval.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
