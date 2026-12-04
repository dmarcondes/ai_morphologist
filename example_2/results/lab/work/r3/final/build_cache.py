"""candidate tables of the final model itself (its own registration pass) -> work/r3/cache/NAME.pkl; reports the frames whose table differs from cache REF
  python3 work/r3/final/build_cache.py NAME [REF] [MODEL]"""
import os, sys, pickle, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab
name = sys.argv[1]; ref = sys.argv[2] if len(sys.argv) > 2 else None; path = sys.argv[3] if len(sys.argv) > 3 else ROOT + '/work/r3/final/op/model.py'
M = lab.model(path); C = lab.build(name, None, 6, path, M.candidates, False)
if ref:
    R = lab.load_cache(ref); nd = [f for f in lab.FIDS if C['T'][f].shape != R['T'][f].shape or np.abs(C['T'][f] - R['T'][f]).max() > 0]
    print('frames whose candidate table differs from %s: %d' % (ref, len(nd)), nd)
