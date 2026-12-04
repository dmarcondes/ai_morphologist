"""E3 item 7 driver: 8 frames over the sessions; per frame three fresh single-threaded processes (true meta twice,
poisoned meta once), at most 3 at a time; compare with the organiser's round-3 outputs bit for bit; hash
operators/final before and after; static grep of operators/final for file/network/meta/id use."""
import os, sys, json, re, glob, hashlib, subprocess, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.abspath(os.path.join(HERE, '..'))
FR = ['f0010', 'f0040', 'f0070', 'f0100', 'f0130', 'f0164', 'f0180', 'f0210']


def dirhash():
    return {os.path.basename(p): hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16] for p in sorted(glob.glob(os.path.join(LAB, 'operators/final/*')))}


h0 = dirhash(); print('operators/final before:', h0)
env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMBA_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')
jobs = [(f, m, t) for f in FR for m, t in [('true', 'a'), ('true', 'b'), ('poison', 'p')]]
res = []; running = []
while jobs or running:
    while jobs and len(running) < 3:
        f, m, t = jobs.pop(0)
        running.append(subprocess.Popen([sys.executable, '-B', '-I', os.path.join(HERE, 'E3_repro_runone.py'), f, m, t], env=env, cwd='/tmp/revE3/repro',
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
    for p in list(running):
        if p.poll() is not None:
            o, e = p.communicate(); running.remove(p)
            if p.returncode: print('FAILED', p.args, e[-2000:])
            else: res.append(json.loads(o.strip().splitlines()[-1]))
    time.sleep(0.2)
h1 = dirhash(); print('operators/final after: ', h1, ' unchanged:', h0 == h1)
print('pycache in operators/final:', glob.glob(os.path.join(LAB, 'operators/final/__pycache__')))
res.sort(key=lambda r: (r['frame'], r['tag']))
for r in res: print(json.dumps(r))
print()
allok = True
for f in FR:
    z = np.load(os.path.join(LAB, 'organiser_runs/round_3/outputs/%s.npz' % f)); m0 = z['mines']; t0 = float(z['threshold'])
    s = []
    for t in 'abp':
        q = np.load('/tmp/revE3/repro/det/%s_%s.npz' % (f, t)); m = q['mines']; th = float(q['threshold'])
        ok = m.shape == m0.shape and m.dtype == m0.dtype and m.tobytes() == m0.tobytes() and th == t0
        allok &= ok; s.append('%s:%s' % (t, 'identical' if ok else 'DIFFERENT shape %s vs %s' % (m.shape, m0.shape)))
    print(f, ' '.join(s))
print('all 24 runs bit-identical to the organiser outputs:', allok)
print('accesses recorded:', sorted({a for r in res for a in r['accesses']}), '; meta accessed in any run:', any('meta' == a for r in res for a in r['accesses']),
      '; unit["id"] read:', any("'id'" in a for r in res for a in r['accesses']))
print('run() time s: max %.2f median %.2f ; import s max %.2f ; peak RSS MB max %.0f median %.0f' % (
    max(r['run_s'] for r in res), float(np.median([r['run_s'] for r in res])), max(r['import_s'] for r in res),
    max(r['peak_rss_mb'] for r in res), float(np.median([r['peak_rss_mb'] for r in res]))))
# static grep
pat = re.compile(r"open\(|np\.load|np\.save|savez|tofile|fromfile|pickle|json|socket|urllib|http|requests|subprocess|os\.system|os\.environ|glob|listdir|scandir|"
                 r"__file__|\bmeta\b|\['id'\]|\"id\"|\bunit\[|import ")
for p in sorted(glob.glob(os.path.join(LAB, 'operators/final/*.py'))):
    for i, line in enumerate(open(p), 1):
        if pat.search(line): print('grep %s:%d: %s' % (os.path.basename(p), i, line.rstrip()[:150]))
