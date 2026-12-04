"""R4 summary: from the SAVED runs (no re-run), the lines quick.py prints: triple sensors / final, at 138 answers on no
box, object-level reliability; for ref3 and the model-R runs. Same code as work/r3/quick.py lines 8-16.
Usage: python3 work/r3/stats/modelR_summary.py ref3 mR mRE mR_lo -> work/r3/tables/modelR_runs.txt"""
import sys, os, io, contextlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import lab, calib
L = []
for name in sys.argv[1:]:
    res = lab.load(name); E = lab.errors(res); Es = lab.errors(res, 'L_sensor'); ms = lab.matched(res, key='L_sensor')[0]; mf = lab.matched(res)[0]
    L.append('%s: sensors %s (%d) [%s], at 138: %s (%d misses) | final %s (%d) [%s], at 138: %s (%d misses)' % (name, lab.triple(Es), Es.sum(), lab.by_session(Es), lab.triple(ms), ms[:, :2].sum(), lab.triple(E), E.sum(), lab.by_session(E), lab.triple(mf), mf[:, :2].sum()))
    out = []; buf = io.StringIO()
    with contextlib.redirect_stdout(buf): calib.tables(res, 'r3', out)
    def short(tag):
        k = [q for q, l in enumerate(out) if l.startswith(tag)][0]; rows = out[k + 2:k + 6]
        return ' '.join(r.split('|')[2].strip().split(' (')[0].replace(' ', '') for r in rows) + ' ; sessions at 0.4-0.6: ' + out[k + 3].split('|')[3].strip()
    L.append('   reliability (mean posterior->mines; bins 0.2-0.4, 0.4-0.6, 0.6-0.8, 0.8-0.95): sensors ' + short('objects, sensors'))
    L.append('   final ' + short('objects, final'))
open(os.path.join(lab.ROOT, 'work/r3/tables/modelR_runs.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
