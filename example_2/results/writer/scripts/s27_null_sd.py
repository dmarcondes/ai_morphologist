"""Standard deviation of the visible ring alignment predicted by the background model with independent pixels,
sqrt((E[w_J^2] + E[w_S^2]) / (2 N)), E[min(W,5)^2] = 2 - 12 exp(-5) for W ~ Exp(1), against the measured one
(writer/work/isotropy_border_reflect.txt, interior). N = number of pixels of the ring of half-width 0.75."""
import numpy as np, re, os
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); Ew2 = 2 - 12 * np.exp(-5)
meas = {}
for line in open(os.path.join(root, 'writer/work/isotropy_border_reflect.txt')):
    m = re.match(r'\s*([0-9.]+)\s+[-+0-9.]+\s+[-+0-9.]+\s+([0-9.]+)', line)
    if m: meas[float(m.group(1))] = float(m.group(2))
yy, xx = np.mgrid[-40:41, -40:41]; rr = np.hypot(yy, xx)
print('E[min(W,5)^2] = %.3f' % Ew2)
for r, sd in meas.items():
    rad = 2.0 * 1.25 ** np.arange(13); r_ = rad[np.argmin(np.abs(np.round(rad, 1) - r))]; N = int((np.abs(rr - np.round(r_, 2)) <= 0.75).sum()); pred = np.sqrt(2 * Ew2 / (2 * N))
    print('r = %5.2f  N = %3d  sd predicted (independent pixels) %.3f  measured %.3f  variance ratio %.1f' % (r_, N, pred, sd, (sd / pred) ** 2))
