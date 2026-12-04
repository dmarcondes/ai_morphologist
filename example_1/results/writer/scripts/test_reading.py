"""Counts over my reading of the 47 answer regions of the sealed test that found no target.

    python3 -B test_reading.py                -> work/test_reading.txt

The reading itself is not computed: it is what I saw in the tiles of fig_test.py (figs/f_test_false_a.png,
figs/f_test_false_b.png, sheets in work/test_tiles), written down below once, tile by tile. It is my reading of the
image and of the paint, not a radiologist's. The script only counts it, sets it beside the reading of the 16 regions of
the training data (Table 8 of the report) and crosses it with the measure of test_prior_answer.py.
Classes: 'vascular'  calcium along a vessel;   'coarse'  one coarse, rim or lucent-centred calcification counted as
several objects;  'calcium'  other calcifications (painted, or bright and sharp);  'body'  one calcification answered
as a new body;  'line'  tissue objects along one fibre, vessel wall, fold or edge, no calcium seen;  'tissue'  tissue
objects that follow no line;  '?'  I cannot tell calcium from tissue."""
import os, pickle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE)

READ = {
    'a1': ('calcium', 'F12'), 'a2': ('line', 'F13'), 'a3': ('calcium', 'F12'), 'a4': ('calcium', 'F12'), 'a5': ('tissue', ''),
    'a6': ('calcium', 'F12'), 'a7': ('calcium', 'F12'), 'a8': ('coarse', 'F11'), 'a9': ('line', 'F13'), 'a10': ('tissue', ''),
    'a11': ('line', 'F13'), 'a12': ('line', 'F13'), 'a13': ('coarse', 'F11'), 'a14': ('tissue', ''),
    'b1': ('calcium', 'F12'), 'b2': ('calcium', 'F12'), 'b3': ('?', ''), 'b4': ('?', 'F14'), 'b5': ('calcium', 'F12'), 'b6': ('line', 'F13'),
    'b7': ('tissue', ''), 'b8': ('calcium', 'F12'), 'b9': ('calcium', 'F12'), 'b10': ('coarse', 'F11'), 'b11': ('coarse', 'F11'),
    'b12': ('coarse', 'F11'), 'b13': ('?', ''), 'b14': ('coarse', 'F11'), 'b15': ('calcium', 'F12 F14'), 'b16': ('line', 'F13'),
    'b17': ('vascular', 'F12'), 'b18': ('vascular', 'F12'), 'b19': ('vascular', 'F12'), 'b20': ('vascular', 'F12'), 'b21': ('vascular', 'F12'),
    'b22': ('vascular', 'F12'), 'b23': ('vascular', 'F12'), 'b24': ('vascular', 'F12 F14'), 'b25': ('vascular', 'F12'), 'b26': ('vascular', 'F12'),
    'b27': ('vascular', 'F12'), 'b28': ('vascular', 'F12'), 'b29': ('coarse', 'F11'), 'b30': ('body', 'F12'), 'b31': ('body', 'F12'),
    'b32': ('calcium', 'F12'), 'b33': ('calcium', 'F12'),
}
# the 16 regions of the training data, as read in Table 8 of the report (rows in its order)
TRAIN = ['line', 'tissue', 'line', 'line', 'line', 'tissue', 'calcium', 'line', 'vascular', 'tissue', 'vascular', 'calcium', 'line', '?', 'coarse', 'coarse']
CALC = ('vascular', 'coarse', 'calcium', 'body'); TISS = ('line', 'tissue')
NTEST, NTRAIN = 120, 76


def main():
    out = open(os.path.join(WR, 'work', 'test_reading.txt'), 'w')

    def P(*a):
        s = ' '.join(str(x) for x in a); print(s); out.write(s+'\n')
    E = pickle.load(open(os.path.join(WR, 'work', 'test_errors.pkl'), 'rb'))
    f = sorted(E['false'], key=lambda a: (a['w'], a['n'], -a['score']))
    no = [a for a in f if not np.isfinite(a['d_target'])]; yes = [a for a in f if np.isfinite(a['d_target'])]
    for k, a in enumerate(no): a['tag'] = f'a{k+1}'
    for k, a in enumerate(yes): a['tag'] = f'b{k+1}'
    assert len(f) == len(READ) == 47 and len(TRAIN) == 16
    for a in f: a['cls'], a['fail'] = READ[a['tag']]
    cnt = lambda L, c: sum(1 for a in L if a['cls'] in c)
    P('reading of the 47 answer regions of the test that found no target (mine, not a radiologist\'s)')
    for c in ('vascular', 'coarse', 'calcium', 'body', 'line', 'tissue', '?'):
        P(f"  {c:9s} {cnt(f, (c,)):2d}   women without targets {cnt(no, (c,)):2d}   women with targets {cnt(yes, (c,)):2d}   training {TRAIN.count(c)}")
    for name, c in (('calcium (all four classes)', CALC), ('tissue (both classes)', TISS), ('cannot tell', ('?',))):
        nt = cnt(f, c); ntr = sum(TRAIN.count(x) for x in c)
        P(f"  {name}: test {nt} on {NTEST} recent images = {nt/NTEST:.3f} per image (women without targets {cnt(no, c)} on 60 = {cnt(no, c)/60:.3f}; "
          f"with targets {cnt(yes, c)} on 60 = {cnt(yes, c)/60:.3f}); training {ntr} on {NTRAIN} = {ntr/NTRAIN:.3f} per image")
    P('  by failure named (a region can carry two): ' + ', '.join(f"{k} {sum(1 for a in f if k in a['fail'].split())}" for k in ('F11', 'F12', 'F13', 'F14')) + f"; none named {sum(1 for a in f if not a['fail'])}")
    P('  pair-rule regions whose group is not answered alone (final score alone < 0): ' + ', '.join(f"{a['tag']} {a['w']} {a['n'][:3].strip('_')} ({a['g']['alone']:.2f})" for a in f if a['g'] is not None and a['g']['alone'] < 0))
    # women without targets: what diagnoses each
    P('women without targets who are diagnosed: classes of their regions, highest final score')
    by = {}
    for a in no: by.setdefault(a['w'], []).append(a)
    ncal = 0
    for w, L in sorted(by.items()):
        cal = any(a['cls'] in CALC for a in L); ncal += cal
        P(f"  {w}: " + ', '.join(f"{a['tag']} {a['cls']} {a['score']:.2f}" for a in L) + ('   -> calcium' if cal else '   -> tissue only'))
    P(f'  diagnosed with a region of calcium: {ncal} of {len(by)}; by tissue regions only: {len(by)-ncal}')
    # by woman, the three women with most regions
    bw = {}
    for a in f: bw[a['w']] = bw.get(a['w'], 0)+1
    top = sorted(bw.items(), key=lambda x: -x[1])[:3]
    P(f"women with most false regions: {top}; together {sum(c for _, c in top)} of 47; false regions in {len(bw)} women")
    # cross with the prior answer
    pp = os.path.join(WR, 'work', 'test_prior_answer.pkl')
    if os.path.exists(pp):
        R = [g for g in pickle.load(open(pp, 'rb')) if g['kind'] == 'false']
        key = {(a['w'], a['n'], round(a['cy']), round(a['cx'])): a for a in f}
        P('constellation of the group in the prior answer (test_prior_answer.py: m reached by at most 5 % of the other women), by class')
        tab = {}
        for g in R:
            a = key[(g['w'], g['n'], round(g['cy']), round(g['cx']))]; a['there'] = g['p'] <= 0.05; a['m'] = g['m']; a['near'] = g['near']
            c = 'calcium' if a['cls'] in CALC else 'tissue' if a['cls'] in TISS else '?'
            t = tab.setdefault(c, [0, 0]); t[0] += a['there']; t[1] += 1
        for c, t in tab.items(): P(f'  {c}: {t[0]} of {t[1]}')
        P('  tags with the constellation in the prior answer: ' + ' '.join(a['tag'] for a in f if a.get('there')))
        P('  regions answered by the writer\'s operator only: ' + '; '.join(
            f"{a['tag']} {a['cls']} m {a['m']} of {a['g']['k']}, in the prior answer {a['there']}, nearest prior region after the shift {a['near'][0]:.1f} mm (score {a['near'][1]:.2f})"
            for a in f if not a['in_lab']))
    out.close()


if __name__ == '__main__':
    main()
