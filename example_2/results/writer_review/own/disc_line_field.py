"""Reviewer check of the sentence after Prop. 3 (axes): 'on the outline of a disc both fields point along the radius'.
Synthetic step-edge discs and thin rings on a noise background; separate ring alignment of the edge field (J) and the line field (S)."""
import sys, os, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, '/lab_writer/writer/scripts/lib')
from common import load_model
M = load_model('/lab_writer/writer/operator'); P = M.PARAMS
rng = np.random.default_rng(0); H, W = 256, 256; yy, xx = np.mgrid[0:H, 0:W]
cv = M.Conv((H, W), int(2.5 * P['radii'].max()) + 4)
print('kind  rho  | at the nearest radius: A_J, A_S (centre pixel) | mean cos(psi) of S-field on ring pixels, weighted share radial')
for kind in ('disc', 'ring'):
    for rho in (2.5, 3.9, 6.1, 9.5, 14.9, 23.3):
        d = np.hypot(yy - 128, xx - 128)
        if kind == 'disc': f = 1.0 / (1 + np.exp((d - rho) / 0.35))      # step edge, slightly anti-aliased
        else: f = np.exp(-0.5 * ((d - rho) / 0.7) ** 2)                  # thin line on the outline
        img = 40 * f + rng.normal(0, 4, (H, W)); ch = [img.astype(np.float32)]
        e1, e2 = M.orientation_field(ch, 1.0, 5.0); l1, l2 = M.line_field(ch, 1.0, 5.0)
        k = int(np.argmin(np.abs(P['radii'] - rho))); r = P['radii'][k]
        AJ = M.ring_alignment(cv, cv.fft(e1, 'constant'), cv.fft(e2, 'constant'), r, 0.75, True)[128, 128]
        AS = M.ring_alignment(cv, cv.fft(l1, 'constant'), cv.fft(l2, 'constant'), r, 0.75, True)[128, 128]
        ring = np.abs(d - r) <= 0.75; phi = np.arctan2(yy - 128, xx - 128)
        cosS = (l1 * np.cos(2 * phi) + l2 * np.sin(2 * phi))[ring]; wS = np.hypot(l1, l2)[ring]
        cosJ = (e1 * np.cos(2 * phi) + e2 * np.sin(2 * phi))[ring]; wJ = np.hypot(e1, e2)[ring]
        print('%s %5.1f | A_J %+.2f  A_S %+.2f | S: sum w cos/sum w %+.2f, share of ring px with cos<0: %.2f, mean w_S %.2f | J: %+.2f, mean w_J %.2f' % (kind, rho, AJ, AS, cosS.sum() / wS.sum(), (cosS < 0).mean(), wS.mean(), cosJ.sum() / wJ.sum(), wJ.mean()))
