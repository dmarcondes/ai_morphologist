"""C10: colour coordinates. The visible statistic with (a) per-channel centring and scaling instead of full whitening,
(b) full whitening with every eigenvalue floored at the pixel-noise variance of its component (noise estimated by the
second-difference estimator on that component). Thermal field unchanged. Method of the variants after reviews/m_whiten.py
(referee M)."""
import os, sys, importlib.util
import numpy as np
_R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
def _mod(tag):
    spec = importlib.util.spec_from_file_location('r1model_' + tag, os.path.join(_R, 'operators', 'round1', 'model.py'))
    m = importlib.util.module_from_spec(spec); sys.modules[spec.name] = m; spec.loader.exec_module(m); return m
_D = _mod('diag'); _F = _mod('floor')
def _whiten_diag(rgb):
    X = rgb.astype(np.float64); mu = X.reshape(-1, 3)[::9].mean(0); sd = X.reshape(-1, 3)[::9].std(0) + 1e-6
    return ((X - mu) / sd).astype(np.float32)
def _whiten_floor(rgb):
    X = rgb.reshape(-1, 3).astype(np.float64); mu = X[::9].mean(0); C = np.cov(X[::9].T) + 1e-6 * np.eye(3); ev, U = np.linalg.eigh(C)
    Z = (rgb.astype(np.float64) - mu) @ U                                   # principal components
    # pixel-noise variance of each component: second differences along rows, var/6
    nv = np.array([np.median(np.abs(np.diff(Z[..., c], 2, axis=1))) ** 2 * (1.4826 ** 2) / 6.0 for c in range(3)])
    return (Z / np.sqrt(np.maximum(ev, nv))).astype(np.float32)
_D.whiten = _whiten_diag; _F.whiten = _whiten_floor
def fields_diag(rgb, lwir, P):
    V, Th = _D.statistics(rgb, lwir, P); return {'V': V, 'Th': Th}
def fields_floor(rgb, lwir, P):
    V, Th = _F.statistics(rgb, lwir, P); return {'V': V, 'Th': Th}
