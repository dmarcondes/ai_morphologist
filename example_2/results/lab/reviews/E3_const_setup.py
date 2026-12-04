"""Reviewer E3 (constants): build a private mirror of the lab pipeline under /tmp/revE3/const/root so that the lab's own
estimation scripts can be re-run without writing anything into the lab.
  * data, work/lib, work/r2, work/r3/layout: symlinks (read only use; none of the scripts run here writes there);
  * work/r3/*.py and work/r3/final/loso_parts.py: COPIES, with two patches only:
      - lab.run: default pool size 6 -> 2 (at most 3 processes: main + 2 workers);
      - final/loso_parts.py: hard-coded ROOT -> the mirror root;
  * work/r3/cache: a real directory holding COPIES of fin2.pkl, base.pkl, cfg_final5.pkl, statcfg_fin2.pkl,
    tailshape_base.pkl (so that every write of the scripts lands in the mirror);
  * work/r3/tables, work/r3/runs: empty real directories.
  python3 reviews/E3_const_setup.py"""
import os, shutil, re
LAB = '/lab'; M = '/tmp/revE3/const/root'
os.makedirs(M + '/work/r3/final', exist_ok=True)
for d in ('work/r3/cache', 'work/r3/tables', 'work/r3/runs'): os.makedirs(os.path.join(M, d), exist_ok=True)
for src, dst in (('data', 'data'), ('work/lib', 'work/lib'), ('work/r2', 'work/r2'), ('work/r3/layout', 'work/r3/layout')):
    p = os.path.join(M, dst)
    if not os.path.lexists(p): os.symlink(os.path.join(LAB, src), p)
for f in ('lab.py', 'labels.py', 'model.py', 'chain.py', 'hyper.py', 'loso.py', 'tailshape.py', 'calib.py', 'quick.py'):
    s = open(os.path.join(LAB, 'work/r3', f)).read()
    if f == 'lab.py':
        n0 = s.count('def run(cache, over=None, nproc=6,')
        s = s.replace('def run(cache, over=None, nproc=6,', 'def run(cache, over=None, nproc=2,'); assert n0 == 1
    open(os.path.join(M, 'work/r3', f), 'w').write(s)
s = open(LAB + '/work/r3/final/loso_parts.py').read(); assert s.count("ROOT = '/lab'") == 1
open(M + '/work/r3/final/loso_parts.py', 'w').write(s.replace("ROOT = '/lab'", "ROOT = '%s'" % M))
for f in ('fin2.pkl', 'base.pkl', 'cfg_final5.pkl', 'statcfg_fin2.pkl', 'tailshape_base.pkl'):
    d = os.path.join(M, 'work/r3/cache', f)
    if not os.path.exists(d): shutil.copy2(os.path.join(LAB, 'work/r3/cache', f), d)
# check: no operator.py anywhere on the paths the scripts insert
for d in (M + '/work/r3', M + '/work/lib'): assert not os.path.exists(os.path.join(d, 'operator.py')), d
print('mirror ready at', M); print(sorted(os.listdir(M + '/work/r3')), sorted(os.listdir(M + '/work/r3/cache')))
