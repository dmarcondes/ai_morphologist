"""Transformations of a frame used to test what the operator does outside the training conditions (s10_eval.py <...> <name>).
Each takes (rgb, lwir) and returns (rgb, lwir); '<name>_back' (optional) maps the answer back to the frame's pixels."""
import numpy as np, os
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

def _scalar(lw):
    lw = lw.astype(np.float32); R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]; return R + G + B * np.clip((G - 160.0) / 60.0, 0, 1)

def grey_scalar(rgb, lw):
    """thermal display in grey, level proportional to the operator's own palette scalar (the same scene, the grey branch)"""
    g = np.clip(np.round(_scalar(lw) / 3.0), 0, 255).astype(np.uint8); return rgb, np.repeat(g[..., None], 3, 2)

def grey_arc(rgb, lw):
    """thermal display in grey, level proportional to the arc length along the palette (curve measured by s05_palette.py)"""
    c = np.load(os.path.join(_ROOT, 'writer/work/palette_curve.npz')); ok = c['cnt'] >= 30; s = c['edges'][ok] + 2.5; med = c['med'][ok]
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(med, axis=0), axis=1))]); g = np.interp(_scalar(lw), s, 255 * arc / arc[-1])
    g = np.clip(np.round(g), 0, 255).astype(np.uint8); return rgb, np.repeat(g[..., None], 3, 2)

def grey_arc_inverted(rgb, lw):
    r, l = grey_arc(rgb, lw); return r, 255 - l

def flip_lr(rgb, lw): return rgb[:, ::-1].copy(), lw[:, ::-1].copy()
def flip_lr_back(m):
    m = m.copy(); m[:, 1] = 639 - m[:, 1]; return m

def thermal_constant(rgb, lw): return rgb, np.full_like(lw, 128)
def visible_constant(rgb, lw): return np.full_like(rgb, 128), lw

def thermal_shift12(rgb, lw):
    """thermal image displaced by 12 px along x beyond what it is (edge replicated): an offset outside the search range"""
    out = np.empty_like(lw); out[:, 12:] = lw[:, :-12]; out[:, :12] = lw[:, :1]; return rgb, out

def half(rgb, lw):
    """both images at half resolution (2x2 means): every mine at half its size in pixels"""
    f = lambda a: np.round(a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 3).astype(np.float32).mean((1, 3))).astype(np.uint8); return f(rgb), f(lw)
def half_back(m):
    m = m.copy(); m[:, :2] = 2 * m[:, :2] + 0.5; return m

def _gain(rgb, g): return np.clip(np.round(rgb.astype(np.float32) * np.array(g, np.float32)), 0, 255).astype(np.uint8)
def wb_a(rgb, lw):
    """white balance of the visible image: gains 1.08, 1.02, 0.84 on R, G, B, rounded and clipped to 8 bits (the reviewer's first row)"""
    return _gain(rgb, (1.08, 1.02, 0.84)), lw
def wb_c(rgb, lw): return _gain(rgb, (1.16, 1.00, 0.92)), lw
def bright130(rgb, lw):
    """exposure: all channels x 1.30, clipped"""
    return _gain(rgb, (1.3, 1.3, 1.3)), lw
def dark060(rgb, lw): return _gain(rgb, (0.6, 0.6, 0.6)), lw
def gamma07(rgb, lw):
    """tone curve of exponent 0.7 on the visible image"""
    return np.clip(np.round(255.0 * (rgb.astype(np.float32) / 255.0) ** 0.7), 0, 255).astype(np.uint8), lw
