"""run work/r3/quick.py (unchanged) with lab.run limited to 3 processes: python3 work/r3/stats/colour3_quick.py CACHE RUN [k=v ...]"""
import os, sys, runpy
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
R3 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, R3); import lab
lab.run.__defaults__ = (None, 3, None, False, None)
sys.argv = [os.path.join(R3, 'quick.py')] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
