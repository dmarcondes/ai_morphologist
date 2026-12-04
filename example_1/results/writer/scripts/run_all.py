"""Run an operator directory on all (or the given) women, one fresh single-threaded process per woman.

    python3 run_all.py <operator_dir> <out_dir> [-j N] [women ...]

Each process is run_one.py. The log of each woman goes to <out_dir>/<woman>/log.txt. Then evaluate.py counts the errors."""
import sys, os, glob, subprocess
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))


def one(args):
    opdir, w, out = args
    os.makedirs(os.path.join(out, w), exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMBA_NUM_THREADS='1')
    with open(os.path.join(out, w, 'log.txt'), 'w') as f:
        r = subprocess.run([sys.executable, os.path.join(HERE, 'run_one.py'), opdir, w, out], stdout=f, stderr=subprocess.STDOUT, env=env)
    return w, r.returncode


def main():
    a = sys.argv[1:]; j = 6
    if '-j' in a:
        i = a.index('-j'); j = int(a[i+1]); del a[i:i+2]
    opdir, out = os.path.abspath(a[0]), os.path.abspath(a[1])
    women = a[2:] or sorted(os.path.basename(d) for d in glob.glob(os.path.join(ROOT, 'data', 'w*')))
    with ThreadPoolExecutor(j) as ex:
        for w, rc in ex.map(one, [(opdir, w, out) for w in women]):
            if rc: print('FAILED', w, rc, flush=True)
    print('done', len(women), 'women ->', out)


if __name__ == '__main__':
    main()
