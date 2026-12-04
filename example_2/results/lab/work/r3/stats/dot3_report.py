"""R10 evidence stated in advance -> work/r3/tables/dot3_results.md (+ dot3_views.tsv).
Inputs: cache 'dot' (aux: dot_max, dot_seconds), runs ref3 and dot, cmp table cmp_ref3__dot.txt, the quick.py log of the
run 'dot' (work/r3/stats/logs/quick_dot.log), reviews/E2_crops_errors.tsv (ids of E's seven bright AP views),
work/r3/tables/dot3_timing_examples.txt.
Definitions:
  half-size of a box = sqrt(h w) / 2, h, w inclusive (as E2_crops_errors.tsv).
  Dot maxima of a frame = local maxima (5x5) of max_{k=0..5} Dot_k (dot3.maxima); background = those > 2 px from every
  box (the organiser's tolerance; S2_F_tophat_rank.py). Box value v = largest maximum inside box + 2 px (0 if none);
  rank = 1 + number of background maxima above v.
  found = the box is taken by an answer of the run at its threshold (L >= 0; evalmines.count); also at the matched
  point (threshold of the run at 138 answers on no box, lab.matched).
  best L = largest final log-odds of an object of the run within box + 2 px (-inf: none)."""
import os, sys, io, re
import numpy as np
_HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(_HERE))
import lab, evalmines
ROOT = lab.ROOT; OUT = f'{ROOT}/work/r3/tables'
C = lab.load_cache('dot'); A = lab.load('ref3'); B = lab.load('dot'); TG = lab.targets()
thrA = lab.matched(A)[1]; thrB = lab.matched(B)[1]

def half(b): return np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1)) / 2
def near(y, x, b, tol=2.0): return (y >= b[0] - tol) & (y <= b[2] + tol) & (x >= b[1] - tol) & (x <= b[3] + tol)
def taken(res, f, thr):
    r = res[f]; b, c = TG[f]; return evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), thr, b, c)['taken']
def bestL(res, f, b):
    r = res[f]; k = near(r['y'], r['x'], b); return float(r['L'][k].max()) if k.any() else -np.inf
def dot_rank(f, j):
    b, _ = TG[f]; d = C['aux'][f]['dot_max']; y, x, v = d[:, 0], d[:, 1], d[:, 2]
    onany = np.zeros(len(d), bool)
    for bb in b: onany |= near(y, x, bb)
    ins = near(y, x, b[j]); vb = float(v[ins].max()) if ins.any() else 0.0
    return 1 + int((v[~onany] > vb).sum()), vb, int((~onany).sum())

TK = {}
for f in lab.FIDS:
    TK[f] = dict(A=taken(A, f, 0.0), B=taken(B, f, 0.0), A138=taken(A, f, thrA), B138=taken(B, f, thrB))
def row(f, j, grp, ident=''):
    b, c = TG[f]; rk, v, nbg = dot_rank(f, j); t = TK[f]
    return dict(group=grp, id=ident, frame=f, session=lab.session(f), box=j, cls=c[j], half=half(b)[j], dot_val=v, dot_rank=rk, n_bg=nbg,
                ref3=int(t['A'][j]), dot=int(t['B'][j]), ref3_138=int(t['A138'][j]), dot_138=int(t['B138'][j]),
                L_ref3=bestL(A, f, b[j]), L_dot=bestL(B, f, b[j]))
# (i) small-mine views
rows = []
for f in ['f%04d' % i for i in range(191, 198)]:
    for j in range(len(TG[f][0])): rows.append(row(f, j, 'f0191-f0197'))
for f in lab.FIDS:
    if lab.session(f) == 'morning' or 191 <= int(f[1:]) <= 197: continue
    b, c = TG[f]
    for j in np.nonzero((half(b) < 8) & ~TK[f]['A'])[0]: rows.append(row(f, j, 'missed small ref3'))
# (ii) E's seven bright AP views
E7 = []
for line in open(f'{ROOT}/reviews/E2_crops_errors.tsv'):
    p = line.rstrip('\n').split('\t')
    if len(p) > 10 and p[1] in ('M117', 'M120', 'M121', 'M122', 'M125', 'M126', 'M137'):
        f = p[2]; bx = np.array([float(p[k]) for k in (6, 7, 8, 9)]); j = int(np.argmin(np.abs(TG[f][0] - bx).sum(1)))
        assert np.abs(TG[f][0][j] - bx).sum() == 0; E7.append(row(f, j, 'E bright AP', p[1]))
cols = ['group', 'id', 'frame', 'session', 'box', 'cls', 'half', 'dot_val', 'dot_rank', 'n_bg', 'ref3', 'dot', 'ref3_138', 'dot_138', 'L_ref3', 'L_dot']
with open(f'{OUT}/dot3_views.tsv', 'w') as fh:
    fh.write('\t'.join(cols) + '\n')
    for r in rows + E7: fh.write('\t'.join(('%.2f' % r[k]) if isinstance(r[k], float) else str(r[k]) for k in cols) + '\n')

md = ['# R10: size-selected lightness extremum (Dot) as a third sensor in bands 0 and 1', '',
      'Written by `work/r3/stats/dot3_report.py`. Statistic: `work/r3/stats/dot3.py` (definition and the origin of each constant in its docstring);',
      'cache `dot`; run `dot` = `quick.py dot dot` with the reference flags (place visible, obj_group L, obj_nlaw null, obj_deconv 1, reference tail_shape for V and Th, Dot shape 1)',
      '+ `sensors=[[["V"]],[["Th"]],[["Dot"]]] use_active=true q_mono=[false,true,false]`. Reference: run `ref3` on cache `base`.', '',
      '**Dot_k** (k = 0..5, r_k = 2..6.1 px): L* (CIELAB); white = open(L, B_S) - open(L, B_L), black = close(L, B_L) - close(L, B_S), B_L = disc of radius 1.5 r_k',
      '(removes a body of radius r_k with its one-pixel blur), B_S = disc of radius r_k/2 (1-3 px: removes blades 1-2 px wide; the 1/2 ratio is referee S\'s);',
      'larger polarity; `M.tail_logp(., 0.90, 0.99)` per radius. Dot = 0 for k = 6..12 (bands 2, 3: no candidates, sensor not applicable). No constant was set on error counts.',
      'Check by eye: `work/r3/tables/dot3_examples.png` (f0195, f0206, f0118: the small pale bodies are among the brightest spots of the Dot map; so are bright stones/straw specks).', '',
      'Rank = 1 + number of the frame\'s Dot maxima (5x5 local maxima of max_k Dot_k) on no box (> 2 px from every box) above the box\'s largest maximum (box + 2 px).',
      'found = taken by an answer at the run\'s threshold (posterior log-odds 0); "@138" = at the run\'s threshold for 138 answers on no box in all frames.', '']
def table(L, title):
    s = [f'### {title}', '', '| id | frame | box | class | half | Dot (nats) | Dot rank / bg maxima | best L ref3 | best L dot | found ref3 | found dot | found @138 ref3 / dot |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in L:
        s.append('| %s | %s | %d | %s | %.1f | %.1f | %d / %d | %.2f | %.2f | %s | %s | %d / %d |' % (r['id'] or '-', r['frame'], r['box'], r['cls'], r['half'], r['dot_val'], r['dot_rank'], r['n_bg'],
                 r['L_ref3'], r['L_dot'], 'yes' if r['ref3'] else 'no', 'yes' if r['dot'] else 'no', r['ref3_138'], r['dot_138']))
    return s + ['']
def summ(L, name):
    if not L: return []
    rk = np.array([r['dot_rank'] for r in L])
    return ['| %s | %d | %d | %d | %d | %d | %d | %.0f | %d | %d |' % (name, len(L), sum(r['ref3'] for r in L), sum(r['dot'] for r in L), sum(r['ref3_138'] for r in L), sum(r['dot_138'] for r in L),
            (rk == 1).sum(), np.median(rk), (rk <= 3).sum(), (rk <= 10).sum())]
md += ['## (i) Small-mine views', '',
       'Set: every box of f0191-f0197 (E\'s ten boxes and the others of those frames), and every box of the noon and afternoon frames with half-size < 8 px that ref3 misses at its threshold.', '',
       '| group | n | found ref3 | found dot | @138 ref3 | @138 dot | Dot rank 1 | median Dot rank | rank <= 3 | rank <= 10 |', '|---|---|---|---|---|---|---|---|---|---|']
G1 = [r for r in rows if r['group'] == 'f0191-f0197']; G2 = [r for r in rows if r['group'] != 'f0191-f0197']
md += summ(G1, 'f0191-f0197 all boxes') + summ([r for r in G1 if not r['ref3']], 'f0191-f0197 missed by ref3')
for s in ('noon', 'afternoon'): md += summ([r for r in G2 if r['session'] == s], f'{s} small missed by ref3 (outside f0191-97)')
md += summ(rows, 'all listed views') + ['']
md += ['Per session (all listed views): found by ref3 / found by dot: ' + '; '.join('%s %d / %d of %d' % (s, sum(r['ref3'] for r in rows if r['session'] == s), sum(r['dot'] for r in rows if r['session'] == s),
       sum(1 for r in rows if r['session'] == s)) for s in ('noon', 'afternoon')), '']
md += table(G1, 'f0191-f0197, every box') + table(G2, 'noon and afternoon boxes with half-size < 8 px missed by ref3')
md += ['## (ii) E\'s bright afternoon AP views (reviews/E2_crops_errors.tsv)', ''] + table(E7, 'M117, M120, M121, M122, M125, M126, M137')
# (iii) answers on no box, cmp
EA = lab.errors(A); EB = lab.errors(B)
md += ['## (iii) Answers on no box and the triple', '', '| session | ref3 AP/AT/no box | dot AP/AT/no box | no box added |', '|---|---|---|---|']
for s in range(3):
    a = EA[lab.SIDX == s].sum(0); b = EB[lab.SIDX == s].sum(0); md.append('| %s | %d/%d/%d | %d/%d/%d | %+d |' % ((lab.SE[s],) + tuple(a) + tuple(b) + (b[2] - a[2],)))
bt = lab.boot(EA, EB); md.append('| all | %d/%d/%d | %d/%d/%d | %+d +- %.1f |' % (tuple(EA.sum(0)) + tuple(EB.sum(0)) + (bt['D'][3], bt['sd'][3])))
md += ['', 'Paired block bootstrap (`python3 work/r3/lab.py cmp ref3 dot`, `work/r3/tables/cmp_ref3__dot.txt`):', '', '```'] + open(f'{OUT}/cmp_ref3__dot.txt').read().rstrip().split('\n') + ['```', '']
# (iv) fitted q of the Dot state
md += ['## (iv) Fitted probability that a mine shows in the Dot sensor', '', 'median over frames of res[f][\'par\'][\'q\'][b, 2] (state 2 = Dot), bands 0 and 1; also its quartiles.', '',
       '| session | band 0 median (q25-q75) | band 1 median (q25-q75) | frames |', '|---|---|---|---|']
for s in lab.SE:
    Q = np.array([np.asarray(B[f]['par']['q'])[:2, 2] for f in lab.FIDS if lab.session(f) == s])
    md.append('| %s | %.3f (%.3f-%.3f) | %.3f (%.3f-%.3f) | %d |' % ((s,) + tuple(np.percentile(Q[:, 0], [50, 25, 75])) + tuple(np.percentile(Q[:, 1], [50, 25, 75])) + (len(Q),)))
import pickle
cfg = pickle.load(open(f'{ROOT}/work/r3/cache/cfg_dot.pkl', 'rb'))
Qm = np.array([np.asarray(B[f]['par']['q'])[0, 2] for f in lab.FIDS if lab.session(f) == 'morning'])
md += ['', 'With q_mono false for the Dot state the model fits one q for all bands (model.py em: q[:1, g]), hence equal columns. Prior of q for the Dot state',
       'estimated by chain.py on the dev frames: Beta%s; prior of a: Gamma%s. Morning frames with fitted q < 0.1: %d of %d; < 0.2: %d.' % (
           tuple(float(round(x, 2)) for x in cfg['prior_q'][2]), tuple(float(round(x, 2)) for x in cfg['prior_a'][2]), (Qm < 0.1).sum(), len(Qm), (Qm < 0.2).sum()),
       'Prior mean of q (Dot state): %.2f. The expectation stated in advance (q near nil in the frosty morning) is NOT met: see the table (the cause is not measured here;' % (
           cfg['prior_q'][2][0] / (cfg['prior_q'][2][0] + cfg['prior_q'][2][1])), 'the prior and the two-sided Dot, which also reads dark bodies, are candidates).', '']
# (v) quick.py lines
ql = open(f'{ROOT}/work/r3/stats/logs/quick_dot.log').read().rstrip().split('\n')
md += ['## (v) quick.py output of run dot (triple, matched point, object-level reliability)', '', '```'] + [l for l in ql if l.startswith('dot:') or l.lstrip().startswith(('reliability', 'final '))] + ['```', '',
       'Reference ref3 (README): sensors 108/101/112, final 93/64/141, 157 misses at 138.', '']
# (vi) timing
sec = np.array([C['aux'][f]['dot_seconds'] for f in lab.FIDS])
md += ['## (vi) Timing of the Dot field', '', 'During the build (3 processes in parallel, one frame per process at a time): median %.2f s per frame, mean %.2f, max %.2f.' % (np.median(sec), sec.mean(), sec.max()),
       'Alone in one process (`work/r3/stats/dot3_examples.py`, min of 3 repeats):', ''] + ['- ' + l for l in open(f'{OUT}/dot3_timing_examples.txt').read().strip().split('\n')] + ['']
open(f'{OUT}/dot3_results.md', 'w').write('\n'.join(md) + '\n'); print('\n'.join(md))
