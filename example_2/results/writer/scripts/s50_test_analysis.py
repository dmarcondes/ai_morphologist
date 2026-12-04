"""The sealed-test results (writer/test/): errors of each operator by session; the writer's predictions P1-P10 against them
where the files allow; frames without an answer; errors against the number of boxes of the frame; the writer's operator
against the lab's final one, paired; and, from the answers alone, their distance to the border and the regularity of their
spacing, in January (writer/work/ev_final) and in May. The test images and boxes are not given: only counts per frame and
the answer points. Writes writer/work/test_analysis.txt"""
import numpy as np, csv, os, json, sys
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); T = os.path.join(root, 'writer/test'); L = []
def rows(d): return list(csv.DictReader(open(os.path.join(T, d, 'errors_by_frame.csv'))))
tod = {r['frame']: r['time_of_day'] for r in csv.DictReader(open(os.path.join(T, 'frames.csv')))}; S = ('morning', 'noon', 'afternoon')
def arr(R, k): return np.array([float(r[k]) for r in R])
L.append('ERRORS BY SESSION: AP not found / AP boxes (share) | AT not found / AT boxes (share) | false points (per frame) | frames | frames without an answer')
for d in ('round_1', 'round_2', 'lab_final', 'writer'):
    R = rows(d); t = np.array([tod[r['frame']] for r in R]); L.append(d)
    for s in S + ('all',):
        m = np.ones(len(R), bool) if s == 'all' else t == s; ap, at, am, tm, fp, an = [arr(R, k)[m].sum() for k in ('mines_ap', 'mines_at', 'ap_missed', 'at_missed', 'false_mines', 'answer_points')]
        L.append('  %-9s %4d / %4d (%.3f) | %4d / %4d (%.3f) | %4d (%.2f) | %3d | %d' % (s, am, ap, am / ap, tm, at, tm / at, fp, fp / m.sum(), m.sum(), (arr(R, 'answer_points')[m] == 0).sum()))
R = rows('writer'); t = np.array([tod[r['frame']] for r in R]); ap, at, am, tm, fp, an = [arr(R, k) for k in ('mines_ap', 'mines_at', 'ap_missed', 'at_missed', 'false_mines', 'answer_points')]
L.append('BOXES PER FRAME (test): AP %.2f, AT %.2f; by session AP %s, AT %s; frames with no box %d, with at most 3 boxes %d' % (ap.mean(), at.mean(), ' '.join('%.2f' % ap[t == s].mean() for s in S), ' '.join('%.2f' % at[t == s].mean() for s in S), ((ap + at) == 0).sum(), ((ap + at) <= 3).sum()))
no = an == 0; L.append('FRAMES WITHOUT AN ANSWER (writer): %d of %d (%.1f%%); their boxes: AP %d, AT %d; by session %s; of them with no box at all: %d' % (no.sum(), len(R), 100 * no.mean(), ap[no].sum(), at[no].sum(), ' '.join('%d' % (no & (t == s)).sum() for s in S), (no & ((ap + at) == 0)).sum()))
L.append('ERRORS BY NUMBER OF AT BOXES IN THE FRAME (writer): frames, AP n.f. share, AT n.f. share, false per frame')
for lo, hi in ((0, 3), (4, 6), (7, 9), (10, 13), (14, 99)):
    m = (at >= lo) & (at <= hi); L.append('  AT boxes %2d-%2d: %3d frames | %.3f | %.3f | %.2f' % (lo, hi, m.sum(), am[m].sum() / max(ap[m].sum(), 1), tm[m].sum() / max(at[m].sum(), 1), fp[m].mean() if m.any() else np.nan))
m = (ap + at) <= 3; L.append('  frames with at most 3 boxes: %d | AP %d of %d | AT %d of %d | false %d' % (m.sum(), am[m].sum(), ap[m].sum(), tm[m].sum(), at[m].sum(), fp[m].sum()))
# paired comparison writer - lab_final
A = rows('lab_final'); d = np.array([[float(R[i][k]) - float(A[i][k]) for k in ('ap_missed', 'at_missed', 'false_mines')] for i in range(len(R))]); blocks = []
for s in S:
    idx = np.nonzero(t == s)[0]; blocks += [idx[i:i + 10] for i in range(0, len(idx), 10)]
rng = np.random.default_rng(0); bt = np.array([sum(d[blocks[j]].sum(0) for j in rng.integers(0, len(blocks), len(blocks))) for _ in range(2000)])
L.append('WRITER minus LAB FINAL (test): AP %+d +- %.1f | AT %+d +- %.1f | false %+d +- %.1f ; frames that differ %d; by session %s' % (d.sum(0)[0], bt.std(0)[0], d.sum(0)[1], bt.std(0)[1], d.sum(0)[2], bt.std(0)[2], (d != 0).any(1).sum(), ' ; '.join('%+d %+d %+d' % tuple(d[t == s].sum(0)) for s in S)))
# predictions
sh = lambda s: (am[t == s].sum() / ap[t == s].sum(), tm[t == s].sum() / at[t == s].sum())
L.append('P1 both miss rates above the held-out January values (0.22, 0.046): AP %.3f, AT %.3f' % (am.sum() / ap.sum(), tm.sum() / at.sum()))
L.append('P2 AP share at least twice the AT share in every session: ' + ' ; '.join('%s %.3f vs %.3f (ratio %.1f)' % (s, *sh(s), sh(s)[0] / sh(s)[1]) for s in S))
L.append('P3 morning has the largest AT share, above 0.067: ' + ' '.join('%s %.3f' % (s, sh(s)[1]) for s in S))
L.append('P4 false points per frame at least 0.76: %.2f; by session %s' % (fp.mean(), ' '.join('%.2f' % fp[t == s].mean() for s in S)))
L.append('P5 at least 1%% of frames without an answer: %.1f%%' % (100 * no.mean()))
# answers alone: border and regularity, January against May
def answers(dirn, frames):
    out = []
    for f in frames:
        z = np.load(os.path.join(dirn, f + '.npz')); m = z['mines']; out.append(m[m[:, 2] >= float(z['threshold'])] if len(m) else np.zeros((0, 3)))
    return out
def stats(ans):
    allp = np.concatenate(ans); db = np.minimum(np.minimum(allp[:, 0], allp[:, 1]), np.minimum(511 - allp[:, 0], 639 - allp[:, 1])); cv = []; sc = allp[:, 2]
    for a in ans:
        if len(a) >= 4:
            D = np.hypot(a[:, 0][:, None] - a[:, 0][None], a[:, 1][:, None] - a[:, 1][None]); np.fill_diagonal(D, np.inf); nn = D.min(1); cv.append(nn.std() / nn.mean())
    return len(allp) / len(ans), (db < 8).mean(), np.median(cv), np.mean(np.array(cv) < 0.3), len(cv), np.median(sc), (sc < 1).mean()
jan = sorted(x[:-4] for x in os.listdir(os.path.join(root, 'writer/work/ev_final')) if x.endswith('.npz')); may = [r['frame'] for r in R]
for name, st in (('January (training)', stats(answers(os.path.join(root, 'writer/work/ev_final'), jan))), ('May (test)', stats(answers(os.path.join(T, 'writer/outputs'), may)))):
    L.append('ANSWERS %-18s: per frame %.2f; within 8 px of the border %.3f; cv of nearest-neighbour distances among the answers of a frame: median %.2f, share of frames below 0.3: %.2f (%d frames with >= 4 answers); median score %.1f, share of answers with score below 1: %.2f' % ((name,) + st))
for s in S:
    st = stats(answers(os.path.join(T, 'writer/outputs'), [f for f in may if tod[f] == s])); L.append('   May %-9s: per frame %.2f; border %.3f; cv median %.2f, below 0.3: %.2f; median score %.1f; score below 1: %.2f' % (s, st[0], st[1], st[2], st[3], st[5], st[6]))
for d in ('lab_final', 'writer'):
    j = json.load(open(os.path.join(T, d, 'test_scores.json'))); L.append('THRESHOLD-FREE (%s): average precision %.3f; boxes found at 0.5 / 1 / 4 answers on no box per frame: AP %.3f / %.3f / %.3f, AT %.3f / %.3f / %.3f' % (d, j['average_precision'], *[j['froc_sensitivity'][k]['anti-personnel'] for k in ('0.5 false per frame', '1 false per frame', '4 false per frame')], *[j['froc_sensitivity'][k]['anti-tank'] for k in ('0.5 false per frame', '1 false per frame', '4 false per frame')]))
L.append('TIME, MEMORY (writer): longest %.1f s, largest %d MB' % (arr(R, 'time_s').max(), arr(R, 'peak_memory_mb').max()))
open(os.path.join(root, 'writer/work/test_analysis.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
