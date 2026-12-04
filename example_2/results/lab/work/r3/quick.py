"""quick look at a configuration: python3 work/r3/quick.py CACHE NAME [--layout r3] [k=v ...] : chain + matched point + object reliability"""
import sys, os, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab, calib, chain
args = sys.argv[1:]; pos = [a for a in args if '=' not in a]; base = lab.parse_kv([a for a in args if '=' in a]); cache, name = pos[:2]
lines = []
cfg = chain.estimate(cache, base, 'r3', None, lambda s: lines.append(s))
res = lab.run(cache, cfg, keep=True); lab.save(res, name); pickle.dump(cfg, open(os.path.join(lab.ROOT, 'work/r3/cache/cfg_%s.pkl' % name), 'wb'))
E = lab.errors(res); Es = lab.errors(res, 'L_sensor'); ms = lab.matched(res, key='L_sensor')[0]; mf = lab.matched(res)[0]
print('%s: sensors %s (%d), at 138: %s (%d misses) | final %s (%d) [%s], at 138: %s (%d misses) | law applied in %d frames' % (name, lab.triple(Es), Es.sum(), lab.triple(ms), ms[:, :2].sum(), lab.triple(E), E.sum(), lab.by_session(E), lab.triple(mf), mf[:, :2].sum(), sum(bool(r['spacing'].get('applied')) for r in res.values())))
out = []; calib.tables(res, 'r3', out) if False else None
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf): calib.tables(res, 'r3', out)
def short(tag):
    k = [q for q, l in enumerate(out) if l.startswith(tag)][0]; rows = out[k + 2:k + 6]
    return ' '.join(r.split('|')[2].strip().split(' (')[0].replace(' ', '') for r in rows) + ' ; sessions at 0.4-0.6: ' + out[k + 3].split('|')[3].strip()
print('   reliability (mean posterior->mines; bins 0.2-0.4, 0.4-0.6, 0.6-0.8, 0.8-0.95): sensors ' + short('objects, sensors')); print('   final ' + short('objects, final'))
open(os.path.join(lab.ROOT, 'work/r3/tables/chain_%s.txt' % name), 'w').write('\n'.join(lines) + '\n'); open(os.path.join(lab.ROOT, 'work/r3/tables/calib_%s.txt' % name), 'w').write('\n'.join(out) + '\n')
