"""run work/r3/quick.py unchanged with at most 3 processes (the lab's limit): lab.run's default nproc set to 3."""
import sys, os, runpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import lab
d = list(lab.run.__defaults__); d[1] = 3; lab.run.__defaults__ = tuple(d)   # (over, nproc, path, keep, fids)
sys.argv = [os.path.join(lab.ROOT, 'work/r3/quick.py')] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
