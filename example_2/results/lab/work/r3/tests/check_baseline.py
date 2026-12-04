"""Checks of the r3 instruments against the r2 runs of the same operator (writes work/r3/tables/instr_NAME_checks.md).

usage: python3 work/r3/tests/check_baseline.py NAME
  1. imp_th_0 (therm_arclen grey, nothing added) vs work/r2/runs/NAME/therm_arclen.npz on the same frames:
     answer rows identical?  counts (AP missed / AT missed / FA) per session from both.
  2. dev (r3 runner, operator via model.detect) vs work/r2/runs/NAME/dev.npz (r2 runner, operator.run).
  3. wall time per frame of every r3 set (median, max) from the per-frame tables.
"""
import os, sys, importlib.util, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
spec = importlib.util.spec_from_file_location('r3_run_instruments', os.path.join(HERE, 'run_instruments.py'))
RI = importlib.util.module_from_spec(spec); sys.modules['r3_run_instruments'] = RI; spec.loader.exec_module(RI)
SES = RI.SES

def counts(z, fids):
    out = {s: [0, 0, 0] for s in ['all'] + SES}
    for f in fids:
        b, c = RI.gt(f); r = RI.EV.count(z[f], float(z[f + '_thr']), b, c)
        for s in ('all', RI.I.T.session_of(f)):
            out[s][0] += r['ap_miss']; out[s][1] += r['at_miss']; out[s][2] += r['fa']
    return out

def main(name):
    L = ['# Checks of the r3 instruments, run `%s`' % name, '']
    for r3, r2 in (('imp_th_0', 'therm_arclen'), ('dev', 'dev')):
        p3 = os.path.join(RI.RUNS, name, r3 + '.npz'); p2 = os.path.join(ROOT, 'work', 'r2', 'runs', name, r2 + '.npz')
        if not (os.path.exists(p3) and os.path.exists(p2)): L += ['%s vs r2 %s: missing run' % (r3, r2), '']; continue
        a = np.load(p3); b = np.load(p2); fids = sorted(f for f in a.files if not f.endswith('_thr'))
        same = [f for f in fids if f in b.files and np.array_equal(a[f], b[f]) and float(a[f + '_thr']) == float(b[f + '_thr'])]
        ca, cb = counts(a, fids), counts(b, fids)
        L += ['## r3 `%s` vs r2 `%s` (%d frames)' % (r3, r2, len(fids)), '',
              'Frames with identical answer rows and threshold: %d of %d.%s' % (len(same), len(fids),
              '' if len(same) == len(fids) else ' Differing: ' + ', '.join(f for f in fids if f not in same)), '',
              '| run | all | morning | noon | afternoon |', '|---|---|---|---|---|',
              '| r3 %s | %s |' % (r3, ' | '.join('%d / %d / %d' % tuple(ca[s]) for s in ['all'] + SES)),
              '| r2 %s | %s |' % (r2, ' | '.join('%d / %d / %d' % tuple(cb[s]) for s in ['all'] + SES)), '',
              'Cells: AP missed / AT missed / FA at the operator threshold.', '']
    L += ['## Operator seconds per frame (4 processes in parallel)', '', '| set | frames | median s | max s |', '|---|---|---|---|']
    tot = 0.0; n = 0
    for p in sorted(glob.glob(os.path.join(RI.RUNS, name, '*_frames.tsv'))):
        sec = []
        for l in open(p).read().splitlines()[1:]:
            x = l.split('\t')
            if len(x) == 16: sec.append(float(x[15]))
        if sec:
            tot += sum(sec); n += len(sec)
            L.append('| %s | %d | %.2f | %.2f |' % (os.path.basename(p)[:-11], len(sec), np.median(sec), max(sec)))
    L += ['', 'Total operator time %.0f s over %d frame runs (%.2f s each); wall time of the runs: see work/r3/runs/%s/run.log.' % (tot, n, tot / max(n, 1), name)]
    # the unit of c: this instrument's s (disc-minus-annulus clutter) against referee P's s (1.4826 MAD of the grey
    # minus its 31 px median filter, reviews/P2_thermal_run.py frame_params), every 9th frame
    from scipy import ndimage as ndi
    I = RI.I; rat = {'at': [], 'ap': []}
    for f in I.T.all_fids()[::9]:
        _, lw, b, _, _ = I.T.load(f); g = I.T.thermal('therm_arclen', lw, f)[0][..., 0].astype(float)
        res = g - ndi.median_filter(g, 31, mode='reflect'); sP = 1.4826 * np.median(np.abs(res - np.median(res)))
        R = I.radii(f)
        for k, salt in (('at', 1), ('ap', 2)): rat[k].append(I.clutter_sd(g, R[k], b, f, salt)[0] / sP)
    L += ['', '## Unit of c: s (this instrument) / s (referee P, pixel residual MAD), %d frames (every 9th)' % len(rat['at']), '',
          '| size | median | 10% | 90% |', '|---|---|---|---|'] + \
         ['| %s | %.2f | %.2f | %.2f |' % (k.upper(), np.median(v), *np.percentile(v, [10, 90])) for k, v in rat.items()]
    log = os.path.join(RI.RUNS, name, 'run.log')
    if os.path.exists(log): L += ['', '```'] + [l for l in open(log).read().splitlines() if ' start ' in l or ' end,' in l] + ['```']
    os.makedirs(RI.TABLES, exist_ok=True)
    open(os.path.join(RI.TABLES, 'instr_%s_checks.md' % name), 'w').write('\n'.join(L) + '\n')

if __name__ == '__main__':
    main(sys.argv[1])
