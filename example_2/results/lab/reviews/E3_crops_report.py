"""E3_crops_report.py -- writes reviews/E3_crops_results.md from reviews/E3_crops_errors.tsv and the scratch outputs of
reviews/E3_crops_eval.py and reviews/E3_crops_tiles.py (/tmp/revE3/crops/eval.json, sheets.json, controls.tsv).
usage: python3 -I reviews/E3_crops_report.py
"""
import sys, json, csv
import numpy as np

sys.dont_write_bytecode = True
LAB = '/lab'
TMP = '/tmp/revE3/crops'
SESS = ['morning', 'noon', 'afternoon']
CLS = ['ap_metal', 'ap_plastic', 'at_metal', 'at_plastic']
BINS = [('<4', 0, 4), ('4-6', 4, 6), ('6-10', 6, 10.0000001), ('>10', 10.0000001, 1e9)]
CATS = ['a_unboxed_ge5', 'a_unboxed_lt5', 'a_probable', 'a0_boxed_site', 'b_no_site', 'c_unregistered']


def read_tsv_sections(p):
    rows = [l.rstrip('\n').split('\t') for l in open(p) if not l.startswith('#')]
    out, hdr = {}, None
    for r in rows:
        if r[0] == 'kind':
            hdr = r; continue
        out.setdefault(r[0], []).append(dict(zip(hdr, r)))
    return out


def main():
    S = read_tsv_sections(f'{LAB}/reviews/E3_crops_errors.tsv')
    M, F, E = S['miss'], S['false'], S['e2']
    ev = json.load(open(f'{TMP}/eval.json')); sh = json.load(open(f'{TMP}/sheets.json'))
    ctrl = list(csv.DictReader(open(f'{TMP}/controls.tsv'), delimiter='\t'))
    thr_used = json.load(open(f'{LAB}/organiser_runs/round_3/summary.json'))['thresholds_used']
    o = ['# E3 crops: every error of organiser_runs/round_3 (final operator), tiles for the reviewer', '',
         'Scripts: `reviews/E3_crops_eval.py` (evaluation, error list, joins), `reviews/E3_crops_tiles.py` (tiles, sheets), '
         '`reviews/E3_crops_report.py` (this file). Error list: `reviews/E3_crops_errors.tsv` (sections miss / false / e2). '
         'Sheets: `reviews/E3_sheets/`.', '',
         '## 1. Counts (operator threshold, PROBLEM.md rule: inside box or within 2 px Euclidean, one-to-one, highest score first, '
         'ties to nearest box centre)', '',
         '| | AP missed | AT missed | answers on no box | answers kept |', '|---|---|---|---|---|',
         f"| this evaluation | {ev['ap']} | {ev['at']} | {ev['fa']} | {ev['n_ans']} |",
         f"| organiser summary.json | {ev['summary']['anti-personnel mines not found']} | {ev['summary']['anti-tank mines not found']} | "
         f"{ev['summary']['answer points that found no mine']} | {ev['summary_answer_points']} |", '']
    same = (ev['ap'], ev['at'], ev['fa'], ev['n_ans']) == (ev['summary']['anti-personnel mines not found'],
                                                          ev['summary']['anti-tank mines not found'],
                                                          ev['summary']['answer points that found no mine'], ev['summary_answer_points'])
    o += [f"Totals equal summary.json: **{'yes' if same else 'NO'}**. Frames whose counts differ from errors_by_frame.csv: "
          f"{len(ev['frames_disagree'])}. Variants of the rule (AP, AT, false): "
          + '; '.join(f'{k} {v}' for k, v in ev['variants'].items()) + '.',
          f"Lab answer-account rows (work/r3/tables/account_final_r3_answers.tsv): {ev['lab_rows']}, joined on frame,y,x: "
          f"{ev['lab_joined']}, not joined: {ev['lab_unjoined']}." + (f" Oddities: {ev['odd']}" if ev['odd'] else ''), '']
    # misses by session x class x half bin
    o += ['## 2. Missed boxes by session x class x half-size (sqrt(h*w)/2, px)', '',
          '| session | class | <4 | 4-6 | 6-10 | >10 | all | boxes touching frame border |', '|---|---|---|---|---|---|---|---|']
    for s in SESS:
        for c in CLS:
            v = [r for r in M if r['session'] == s and r['cls'] == c]
            if not v:
                continue
            n = [sum(lo <= float(r['half']) < hi for r in v) for _, lo, hi in BINS]
            o.append(f"| {s} | {c} | " + ' | '.join(map(str, n)) + f" | {len(v)} | {sum(r['touches_border'] == '1' for r in v)} |")
    n = [sum(lo <= float(r['half']) < hi for r in M) for _, lo, hi in BINS]
    o.append('| all | all | ' + ' | '.join(map(str, n)) + f" | {len(M)} | {sum(r['touches_border'] == '1' for r in M)} |")
    o += ['', 'Bins: <4 = half < 4; 4-6 = 4 <= half < 6; 6-10 = 6 <= half <= 10; >10 = half > 10.', '']
    tb = [r for r in M if r['touches_border'] == '1']; nb2 = sum(int(r['dist_frame_border']) <= 2 for r in M)
    o += [f"Misses touching the frame border (box reaches row 0/511 or column 0/639): {len(tb)} of {len(M)} "
          f"(AP {sum(r['cls'].startswith('ap') for r in tb)}, AT {sum(r['cls'].startswith('at') for r in tb)}; "
          f"by session " + ', '.join(f"{s} {sum(r['session'] == s for r in tb)}" for s in SESS) +
          f"); within 2 px of the border: {nb2}. Ids: {' '.join(r['id'] for r in tb)}.", '']
    nc0 = sum(r['n_cand'] == '0' for r in M); thr_taken = [r for r in M if r['best_taken_by_box'] not in ('',)]
    bs = np.array([float(r['best_score']) for r in M if r['best_score']])
    o += ['Answers at missed boxes (any score, inside box + 2 px): '
          f"none at all {nc0}; at least one {len(M) - nc0}; best answer >= threshold but taken by another box "
          f"{len(thr_taken)} ({' '.join(r['id'] + '->box' + r['best_taken_by_box'] for r in thr_taken)}). "
          f"Best score among misses with a candidate: median {np.median(bs):.3f}, quartiles {np.percentile(bs, 25):.3f} / "
          f"{np.percentile(bs, 75):.3f}, max {bs.max():.3f} (thresholds used by the operator: {thr_used}).", '']
    o += ['Misses by the lab\'s site (work/r3/layout/layouts.pkl box_sites; pseudo-rows NO_SITE = unregistered frame, '
          'SLIP = slip box), sites with >= 3 misses:', '', '| lab label | misses | AP | AT | ids |', '|---|---|---|---|---|']
    labs = {}
    for r in M:
        labs.setdefault(r['lab_label'], []).append(r)
    for k, v in sorted(labs.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        if len(v) >= 3:
            o.append(f"| {k} | {len(v)} | {sum(r['cls'].startswith('ap') for r in v)} | {sum(r['cls'].startswith('at') for r in v)} | "
                     f"{' '.join(r['id'] for r in v)} |")
    o += ['', f"Labels with 1-2 misses: {sum(1 for v in labs.values() if len(v) < 3)} labels, "
          f"{sum(len(v) for v in labs.values() if len(v) < 3)} misses. Every per-label miss count equals the lab's "
          f"account_final_r3_objects.tsv n_missed (checked in E3_crops_eval.py).", '']
    # answers on no box
    o += ['## 3. Answers on no box by the lab\'s category and session', '',
          '| lab category | ' + ' | '.join(SESS) + ' | all |', '|---|---|---|---|---|']
    for c in CATS:
        n = [sum(r['lab_category'] == c and r['session'] == s for r in F) for s in SESS]
        o.append(f'| {c} | ' + ' | '.join(map(str, n)) + f' | {sum(n)} |')
    n = [sum(r['session'] == s for r in F) for s in SESS]
    o.append('| all | ' + ' | '.join(map(str, n)) + f' | {sum(n)} |')
    sc = np.array([float(r['score']) for r in F]); dnb = np.array([float(r['dist_nearest_box']) for r in F])
    dfb = np.array([float(r['dist_frame_border']) for r in F])
    o += ['', f"Scores: median {np.median(sc):.3f}, max {sc.max():.3f}; {int((sc < 1).sum())} below 1, "
          f"{int((sc >= 5).sum())} at or above 5. Distance to the nearest box: <= 5 px {int((dnb <= 5).sum())}, "
          f"5-20 px {int(((dnb > 5) & (dnb <= 20)).sum())}, > 20 px {int((dnb > 20).sum())}, frames with no box {int(np.isinf(dnb).sum())}. "
          f"Nearest box is a missed box: {sum(r['nearest_box_missed'] == '1' for r in F)}. "
          f"Within 5 px of the frame border: {int((dfb <= 5).sum())}.", '']
    # persistence
    e2m = [r for r in E if r['e2_kind'] == 'miss']; e2f = [r for r in E if r['e2_kind'] == 'false']
    o += ['## 4. Persistence vs round 2 (reviews/E2_crops_errors.tsv)', '',
          'Misses joined on same frame and same box; answers on no box on same frame and within 3 px.', '',
          '| | round 2 errors | still errors now | gone | round 3 errors | of them persisting | new |', '|---|---|---|---|---|---|---|']
    for nm, e2, cur in (('AP missed', [r for r in e2m if r['cls'].startswith('ap')], [r for r in M if r['cls'].startswith('ap')]),
                        ('AT missed', [r for r in e2m if r['cls'].startswith('at')], [r for r in M if r['cls'].startswith('at')]),
                        ('all missed', e2m, M), ('answers on no box', e2f, F)):
        st = sum(r['still_error'] == '1' for r in e2)
        pe = sum(bool(r['e2_id']) for r in cur)
        o.append(f'| {nm} | {len(e2)} | {st} | {len(e2) - st} | {len(cur)} | {pe} | {len(cur) - pe} |')
    o += ['', 'Round-2 errors that are gone, what is there now (round-2 ids):', '']
    for r in sorted({r['now'] for r in E if r['still_error'] == '0'}):
        v = [q for q in E if q['still_error'] == '0' and q['now'] == r]
        o.append(f"- {v[0]['e2_kind']} / {r}: {len(v)} ({' '.join(q['e2_id'] for q in v)})")
    o += ['', 'New errors (not in round 2):', '',
          f"- misses: {' '.join(r['id'] for r in M if not r['e2_id'])}",
          f"- answers on no box: {' '.join(r['id'] for r in F if not r['e2_id'])}", '',
          'By session (round 3 errors, persisting / new):', '', '| session | misses persisting | misses new | false persisting | false new |',
          '|---|---|---|---|---|']
    for s in SESS:
        o.append(f"| {s} | {sum(bool(r['e2_id']) for r in M if r['session'] == s)} | {sum(not r['e2_id'] for r in M if r['session'] == s)} | "
                 f"{sum(bool(r['e2_id']) for r in F if r['session'] == s)} | {sum(not r['e2_id'] for r in F if r['session'] == s)} |")
    # sheets
    o += ['', '## 5. Sheets (reviews/E3_sheets/)', '',
          'Each tile: visible | thermal, side max(64, 4 x max(h,w)) px around the box centre (answers on no box: '
          'max(64, 4 x median box size of the frame) around the answer), nearest-neighbour to 192 px. Box outline just '
          'outside the box: green found, red missed (own box thicker). Crosses: yellow = score >= threshold, cyan = below. '
          'Top-left of each image: score of the answer nearest the tile centre. Caption: id, frame, session, round-2 id or '
          '"new"; class or "no box", half-size; best score in box+2 px (misses) / nearest box distance and edge distance (answers); '
          'lab site label / category; tile side and scale. Sort: misses session, class, half-size; answers session, score '
          'descending; controls session, class.', '', '| sheet | n | ids |', '|---|---|---|']
    for fn, ids in sh['index'].items():
        o.append(f"| {fn} | {len(ids)} | {' '.join(ids)} |")
    o += ['', 'Controls (found boxes, seed 20261129; allocation per session/class stratum: chosen / found boxes): ' +
          ', '.join(f'{k} {v[0]}/{v[1]}' for k, v in sh['alloc'].items()) + '.', '',
          'Controls: ' + '; '.join(f"{r['id']} {r['frame']} b{r['box']} {r['cls']}" for r in ctrl) + '.', '']
    open(f'{LAB}/reviews/E3_crops_results.md', 'w').write('\n'.join(o))
    print('\n'.join(o))


if __name__ == '__main__':
    main()
