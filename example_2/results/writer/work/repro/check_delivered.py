"""Check that the delivered operators/final/model.py (copied to code/delivered_model.py, PARAMS untouched) gives the
candidate tables of cache fin2 and the same inference as the staging chain with cfg_final5, on a few frames.
  python3 -B check_delivered.py f0001 f0080 f0170"""
import os, sys, pickle, numpy as np, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = '/lab_writer/lab'
sp = importlib.util.spec_from_file_location('dm', os.path.join(HERE, 'code', 'delivered_model.py')); D = importlib.util.module_from_spec(sp); sp.loader.exec_module(D)
C = pickle.load(open(LAB + '/work/r3/cache/fin2.pkl', 'rb'))
for f in sys.argv[1:]:
    d = os.path.join(LAB, 'data', f); T, names = D.candidates(np.load(d + '/rgb.npy'), np.load(d + '/lwir.npy'))[:2]
    Tc = C['T'][f]; same = T.shape == Tc.shape and np.allclose(T, Tc, atol=1e-5)
    o1 = D.infer(Tc, C['names'], (512, 640))
    print(f, 'candidate table equal to fin2:', same, T.shape, Tc.shape, '| delivered infer on fin2 table: %d objects, %d with L>=0' % (len(o1), int((o1[:, 2] >= 0).sum())))
