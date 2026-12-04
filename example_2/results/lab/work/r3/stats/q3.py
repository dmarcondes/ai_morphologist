"""run work/r3/quick.py (or another work/r3 script) with lab.run limited to 3 processes:
  python3 work/r3/stats/q3.py work/r3/quick.py ARGS..."""
import sys, os, runpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import lab
d = list(lab.run.__defaults__); d[1] = 3; lab.run.__defaults__ = tuple(d)
script = sys.argv[1]; sys.argv = sys.argv[1:]; runpy.run_path(script, run_name='__main__')
