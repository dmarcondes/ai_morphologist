"""E3 item 6a: run the lab's own `lab.py cmp r2:final_r2 final_r3` from a byte-identical copy in /tmp, with the
lab's runs symlinked read-only and the output table (work/r3/tables/cmp_*.txt) redirected into /tmp."""
import os, sys, shutil, subprocess, filecmp
LAB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
B = '/tmp/revE3/repro/labroot'
if os.path.exists(B): shutil.rmtree(B)
for d in ['work/r3/runs', 'work/r2/runs', 'work/r3/tables', 'work/lib']: os.makedirs(os.path.join(B, d))
for f in ['work/r3/lab.py', 'work/lib/evalmines.py']:
    shutil.copy(os.path.join(LAB, f), os.path.join(B, f)); assert filecmp.cmp(os.path.join(LAB, f), os.path.join(B, f), shallow=False)
os.symlink(os.path.join(LAB, 'data'), os.path.join(B, 'data'))
os.symlink(os.path.join(LAB, 'work/r3/runs/final_r3'), os.path.join(B, 'work/r3/runs/final_r3'))
os.symlink(os.path.join(LAB, 'work/r2/runs/final_r2'), os.path.join(B, 'work/r2/runs/final_r2'))
env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
print('copies of lab.py and evalmines.py byte-identical to the lab\'s; running cmp r2:final_r2 final_r3', flush=True)
subprocess.run([sys.executable, '-B', os.path.join(B, 'work/r3/lab.py'), 'cmp', 'r2:final_r2', 'final_r3'], env=env, cwd='/tmp/revE3/repro', check=True)
print('lab table quoted by the report (work/r3/tables/cmp_r2_final_r2__final_r3.txt):')
print(open(os.path.join(LAB, 'work/r3/tables/cmp_r2_final_r2__final_r3.txt')).read())
print('identical to the reproduction:', open(os.path.join(LAB, 'work/r3/tables/cmp_r2_final_r2__final_r3.txt')).read() == open(os.path.join(B, 'work/r3/tables/cmp_r2_final_r2__final_r3.txt')).read())
