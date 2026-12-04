"""statistics of the staged final model (work/r2/final/model.py) for run3.py; P overrides pass through
(e.g. eta_two=0.65)."""
import os, sys, importlib.util
_p = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'final', 'model.py'))
_sp = importlib.util.spec_from_file_location('staged_final_model', _p); M = importlib.util.module_from_spec(_sp); sys.modules[_sp.name] = M; _sp.loader.exec_module(M)
def fields(rgb, lwir, P):
    Q = dict(M.PARAMS); Q.update({k: v for k, v in P.items() if k in ('eta_two', 'log_offset', 'orders')})
    return M.statistics(rgb, lwir, Q)
