# Reviewer M2, group anatomy, stage 2. python reviews/M2/ga_tab.py > /tmp/M2/ga_tables.md   (reads /tmp/M2/ga/<w>.pkl written by ga_run.py,
# the lab's targets via work/lab/evalreg.py (read-only, its cache work/r2/targets_cache.pkl exists), and work/r2/out_FINAL for the check).
# Tables of the composition of every answered / time-dismissed group of the final operator. A measurement, nothing is tuned.
import sys, math, pickle, json, numpy as np
sys.path.insert(0, 'work/lab')
from evalreg import targets, evaluate
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
TH = math.log(7); L4 = math.log10(4.0); L2 = math.log10(2.0); SUP = 15.0; EPS_GROUP = 1.0
D = {w: pickle.load(open(f'/tmp/M2/ga/{w}.pkl', 'rb')) for w in WOMEN}
F = {w: pickle.load(open(f'work/r2/out_FINAL/{w}.pkl', 'rb')) for w in WOMEN}
P = lambda *a: print(*a)


def same(a, b, tol=0.51): return abs(a[0]-b[0]) <= tol and abs(a[1]-b[1]) <= tol


def comp(w, im, mem):
    d = D[w]['img'][im]; mem = np.asarray(mem, int); S = d['S'][mem]; hb = d['ib'][mem] >= 0; own = S >= TH
    return dict(n_own=int(own.sum()), n_body=int(hb.sum()), n_bo=int((own & hb).sum()), n_marks=int((~own).sum()), n_neg=int((S < 0).sum()),
                n_paint=int(d['paint'][mem].sum()), smax=float(S.max()), smed=float(np.median(S)), area=float(d['A'][mem].sum()), k=len(mem),
                mem=[(float(d['yx'][i, 0]), float(d['yx'][i, 1]), float(d['S'][i]), bool(d['ib'][i] >= 0), float(d['A'][i]), bool(d['paint'][i])) for i in mem])


def label(w, im, regs):
    """per answer region (cy, cx, score): TARGET / FALSE as evalreg.evaluate counts them (nearest target within 2 mm, highest score wins)."""
    n, dts = targets(w, im); lab = ['FALSE']*len(regs); cand = {}
    for ai, (cy, cx, sc) in enumerate(regs):
        if n == 0: continue
        dd = [dt[int(round(cy)), int(round(cx))] for dt in dts]; k = int(np.argmin(dd))
        if dd[k] <= 2.0: cand.setdefault(k, []).append((sc, ai))
    for k, l in cand.items(): l.sort(reverse=True); lab[l[0][1]] = 'TARGET'
    return lab


def in_target(w, im, cy, cx):
    n, dts = targets(w, im)
    return n > 0 and min(dt[int(round(cy)), int(round(cx))] for dt in dts) <= 2.0


def short(im): return im.split('_')[0]


# ---------- rows ----------
rows = []; chk = []
for w in WOMEN:
    for im in IM:
        d = D[w]['img'][im]; rnd = im.split('_')[1]; A = D[w]['ans'][(rnd, True)].get(im, [])
        assert len(A) == len(d['regs']) == len(F[w][im]['regs'])
        assert all(same(a, b, 1e-6) and abs(a[2]-b[2]) < 1e-9 for a, b in zip(d['regs'], F[w][im]['regs'])), (w, im)   # identical to the lab's final run
        lab = label(w, im, d['regs']) if rnd == 'recent' else [None]*len(A)
        log = D[w]['log'].get(im, {}); reg = log.get('reg')
        for g, (cy, cx, sc), lb in zip(A, d['regs'], lab):
            c = comp(w, im, g['mem']); assert c['k'] == g['k'], (w, im, c['k'], g['k'])
            alone = g['score']-L4
            if g['k'] == 1: path = 'new body'
            elif alone >= 0: path = 'single' + ('(+pair)' if g['final'] > alone+1e-9 else '')
            else: path = 'view pair'
            if rnd == 'prior': ts = '-'
            elif reg is None and not log: ts = 'no prior/pl'
            elif reg is not None and reg[0] <= EPS_GROUP:
                if g['k'] == 1: ts = 'new body, reg NFA %.2g' % reg[0]
                else:
                    t = [x for x in log['groups'] if same((x[0], x[1]), (g['cy'], g['cx']))]; assert len(t) == 1, (w, im, g['cy'])
                    t = t[0][4]; ts = 'reg %.2g: old %d new %d gone %d, Pe %.2g Pc %.2g' % (reg[0], t['n_old'], t['n_new'], t['n_gone'], t['pe'], t['pc'])
            else: ts = 'unreg (NFA %s): frame rules passed' % ('none' if reg is None else '%.2g' % reg[0])
            onp = 'yes' if c['n_paint'] > 0 else 'no'
            ncal = len(g['cal']); npro = int((d['S'][np.asarray(g['cal'], int)] < TH).sum()) if ncal else 0
            rows.append(dict(w=w, im=im, rnd=rnd, cy=g['cy'], cx=g['cx'], r=g['r'], s=g['s'], score=g['score'], final=g['final'], path=path, ts=ts,
                             lab=(lb if rnd == 'recent' else ('paint' if onp == 'yes' else 'no paint')), kind='answered', ncal=ncal, npro=npro, g=g, **c))
    for im in IM[:2]:                                   # groups dismissed by a time rule (registered rule, or the frame rules)
        d = D[w]['img'][im]; log = D[w]['log'].get(im, {}); reg = log.get('reg')
        dis = [(x[0], x[1], x[2], 'frame rule %s (unreg, NFA %s)' % (x[0], 'none' if reg is None else '%.2g' % reg[0])) for x in D[w]['dismissed'].get(im, [])]
        dis = [(x[1], x[2], x[3]) for x in dis]
        dis += [(x[0], x[1], 'reg %.2g UNCHANGED: old %d new %d gone %d, Pe %.2g Pc %.2g' % (reg[0], x[4]['n_old'], x[4]['n_new'], x[4]['n_gone'], x[4]['pe'], x[4]['pc']))
                for x in log.get('groups', []) if x[3]]
        for cy, cx, ts in dis:
            g = [x for x in d['single'] if same((x['cy'], x['cx']), (cy, cx))]; assert len(g) == 1, (w, im, cy, cx); g = g[0]
            c = comp(w, im, g['mem']); ncal = len(g['cal']); npro = int((d['S'][np.asarray(g['cal'], int)] < TH).sum()) if ncal else 0
            rows.append(dict(w=w, im=im, rnd='recent', cy=cy, cx=cx, r=g['r'], s=g['s'], score=g['score'], final=float('nan'), path='(alone %.2f)' % (g['score']-L4),
                             ts=ts, lab='TARGET' if in_target(w, im, cy, cx) else 'FALSE', kind='dismissed', ncal=ncal, npro=npro, g=g, **c))
for r in rows: r['name'] = f"{r['w']}{short(r['im'])}({r['cy']:.0f},{r['cx']:.0f})"
REC = [r for r in rows if r['kind'] == 'answered' and r['rnd'] == 'recent']; DIS = [r for r in rows if r['kind'] == 'dismissed']
PRI = [r for r in rows if r['rnd'] == 'prior']


def counts(keep):
    """the four error counts when only the recent answered groups in keep are answered (centroids of the groups)."""
    ans = {(w, im): [] for w in WOMEN for im in IM[:2]}
    for r in keep: ans[(r['w'], r['im'])].append((r['cy'], r['cx'], r['final']))
    e = evaluate(ans, WOMEN)
    return e['regions_missed'], e['regions_false'], e['women_missed'], e['women_false']


# ---------- re-computation of the pairs and of the new bodies under a requirement (stage after the time rules) ----------
def recompute(req):
    """req(composition) -> bool. Candidates after the time rules and their pair scores are those captured from the operator; a candidate
    failing req is neither answered nor a partner; pairs one to one by decreasing score; new bodies exempt from req (k = 1), near-test redone."""
    keep = []
    for w in WOMEN:
        pl = [p for p in D[w]['pairs'] if p['cur'] == ('recent', True)]; assert len(pl) == 1, w; p = pl[0]
        names = ['CC_recent', 'MLO_recent']; cand = {}
        for nm, L in zip(names, (p['A'], p['B'])):
            d = D[w]['img'][nm]; cl = []
            for (cy, cx, sc) in L:
                g = [x for x in d['single'] if same((x['cy'], x['cx']), (cy, cx))]; assert len(g) == 1; g = g[0]
                cl.append(dict(g=g, ok=req(comp(w, nm, g['mem'])), final=sc-L4, cy=cy, cx=cx))
            cand[nm] = cl
        ua = set(); ub = set()
        for i, j, sc in sorted(p['pr'], key=lambda t: -t[2]):
            if not (cand['CC_recent'][i]['ok'] and cand['MLO_recent'][j]['ok']): continue
            if i in ua or j in ub: continue
            ua.add(i); ub.add(j); s2 = sc-L2
            for nm, x in (('CC_recent', i), ('MLO_recent', j)): cand[nm][x]['final'] = max(cand[nm][x]['final'], s2)
        for nm in names:
            out = [c for c in cand[nm] if c['ok'] and c['final'] >= 0]; px = D[w]['img'][nm]['px']
            for c in out: keep.append(dict(w=w, im=nm, cy=c['cy'], cx=c['cx'], final=c['final'], name=f"{w}{short(nm)}({c['cy']:.0f},{c['cx']:.0f})"))
            for (cy, cx, A, sc, near) in D[w]['log'].get(nm, {}).get('new', []):
                if sc >= 0 and not any(math.hypot(c['cy']-cy, c['cx']-cx)*px <= SUP for c in out):
                    keep.append(dict(w=w, im=nm, cy=cy, cx=cx, final=sc, name=f"{w}{short(nm)}({cy:.0f},{cx:.0f})"))
    return keep


def fmt_counts(c): return f"{c[0]} missed / {c[1]} false / {len(c[2])} women missed {' '.join(c[2])} / {len(c[3])} false women {' '.join(c[3])}"


# ---------- output ----------
base = counts(REC); P('## Reproduction'); P()
P(f'Recent answered groups: {len(REC)} ({sum(r["lab"] == "TARGET" for r in REC)} TARGET, {sum(r["lab"] == "FALSE" for r in REC)} FALSE); counts: {fmt_counts(base)}.')
P(f'Groups dismissed by a time rule: {len(DIS)}. Prior answered regions: {len(PRI)}. Every answered region (place, score) equals work/r2/out_FINAL.')
rb = recompute(lambda c: True); P(f'Re-computation of pairs/new bodies with no requirement: {len(rb)} answers, {fmt_counts(counts(rb))} (sanity check).'); P()


def table(L, title):
    P(f'### {title}'); P()
    P('| group | k | r mm | s | single | final | path | time rule | label | own | body | b&own | marks (<0) | paint | max S | med S | body mm2 | cal/prom |')
    P('|' + '---|'*18)
    for r in L:
        fin = '-' if r['final'] != r['final'] else '%.2f' % r['final']
        P(f"| {r['name']} | {r['k']} | {r['r']:.1f} | {r['s']:.1f} | {r['score']:.2f} | {fin} | {r['path']} | {r['ts']} | {r['lab']} | {r['n_own']} | {r['n_body']} | {r['n_bo']} | "
          f"{r['n_marks']} ({r['n_neg']}) | {r['n_paint']} | {r['smax']:.1f} | {r['smed']:.1f} | {r['area']:.2f} | {r['ncal']}/{r['npro']} |")
    P()


table(REC, f'(a) Recent answered regions ({len(REC)})'); table(DIS, f'(b) Recent groups dismissed by a time rule ({len(DIS)})')
table(PRI, f'(c) Prior answered regions ({len(PRI)}); label = at least one member on paint')

bins = lambda v: str(v) if v < 3 else '>=3'


def cross(L, key, labs, title, vals):
    P(f'**{title}**'); P()
    P('| ' + key + ' | ' + ' | '.join(labs) + ' | groups (cells with <= 8) |'); P('|' + '---|'*(len(labs)+2))
    for v in vals:
        cells = [[r for r in L if r['lab'] == lb and r['_b'] == v] for lb in labs]
        names = '; '.join(f"{lb}: " + ', '.join(r['name'] for r in c) for lb, c in zip(labs, cells) if 0 < len(c) <= 8)
        P(f'| {v} | ' + ' | '.join(str(len(c)) for c in cells) + f' | {names} |')
    P()


def crosses(L, labs, nm):
    for key, f, vals in (('n_own', lambda r: bins(r['n_own']), ['0', '1', '2', '>=3']), ('n_body', lambda r: bins(r['n_body']), ['0', '1', '2', '>=3']),
                         ('s', lambda r: '%.1f' % r['s'], sorted({'%.1f' % r['s'] for r in L}, key=float))):
        for r in L: r['_b'] = f(r)
        cross(L, key, labs, f'{nm} by {key}', vals)


P('## Summary 1: recent answered regions, TARGET vs FALSE'); P()
crosses(REC, ['TARGET', 'FALSE'], 'Recent answered')
P('## Summary 2: hypothetical requirements on the composition (a measurement, not a proposal)'); P()
REQ = [('n_own >= 1', lambda c: c['n_own'] >= 1), ('n_own >= 2', lambda c: c['n_own'] >= 2), ('n_body >= 1', lambda c: c['n_body'] >= 1),
       ('n_own + n_body_not_own >= 2', lambda c: c['n_own']+c['n_body']-c['n_bo'] >= 2)]
P('| requirement | TARGET regions failing | FALSE regions failing | filter only: missed / false / women missed / false women | pairs re-computed: same |')
P('|---|---|---|---|---|')
for nm, f in REQ:
    grp = [r for r in REC if r['k'] > 1]; ft = [r['name'] for r in grp if r['lab'] == 'TARGET' and not f(r)]; ff = [r['name'] for r in grp if r['lab'] == 'FALSE' and not f(r)]
    c1 = counts([r for r in REC if r['k'] == 1 or f(r)]); c2 = counts(recompute(f))
    s = lambda c: f"{c[0]} / {c[1]} / {len(c[2])} {' '.join(c[2])} / {len(c[3])} {' '.join(c[3])}"
    P(f"| {nm} | {len(ft)}: {', '.join(ft)} | {len(ff)}: {', '.join(ff)} | {s(c1)} | {s(c2)} |")
P()
P('## Summary 3: prior answered regions, member on paint vs not'); P()
crosses(PRI, ['paint', 'no paint'], 'Prior answered')
P('## Summary 4: members of the false regions and of the groups at the missed targets'); P()
P('Member: (row,col) S, B = has a body (area mm2), p = within 4 px of paint.'); P()
for r in [r for r in REC if r['lab'] == 'FALSE'] + [r for r in DIS if r['lab'] == 'TARGET']:
    m = sorted(r['mem'], key=lambda t: -t[2])
    P(f"- **{r['name']}** ({r['kind']}, {r['lab']}): " + '; '.join(f"({y:.0f},{x:.0f}) {s:.1f}{' B%.2f' % a if b else ''}{' p' if p else ''}" for y, x, s, b, a, p in m))
P()
for w in WOMEN:                                         # every missed target: the single-image groups within 2 mm of it
    for im in IM[:2]:
        n, dts = targets(w, im); found = set()
        for r in REC:
            if r['w'] == w and r['im'] == im and r['lab'] == 'TARGET':
                found.add(int(np.argmin([dt[int(round(r['cy'])), int(round(r['cx']))] for dt in dts])))
        for j in range(n):
            if j in found: continue
            near = [g for g in D[w]['img'][im]['single'] if dts[j][int(round(g['cy'])), int(round(g['cx']))] <= 2.0]
            P(f"- missed target {w} {short(im)} #{j}: " + ('no single-image group within 2 mm' if not near else
              '; '.join(f"group ({g['cy']:.0f},{g['cx']:.0f}) k {g['k']} single {g['score']:.2f}" for g in near)))
pickle.dump([{k: v for k, v in r.items() if k not in ('g',)} for r in rows], open('/tmp/M2/ga_rows.pkl', 'wb'))
