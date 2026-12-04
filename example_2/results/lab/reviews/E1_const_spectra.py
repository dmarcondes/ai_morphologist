# Referee: resolution of rgb and lwir from power spectra (item 4). Reads data/ only; thermal_scalar imported by path.
import numpy as np, importlib.util
L = '/lab'
spec = importlib.util.spec_from_file_location('lab_model_ro', f'{L}/operators/final/model.py')
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
H, W = 512, 640
wy = np.hanning(H)[:, None]; wx = np.hanning(W)[None, :]; win2 = wy * wx
fy = np.fft.fftfreq(H); fx = np.fft.fftfreq(W)
FR = np.hypot(fy[:, None], fx[None, :])
nb = 120; edges = np.linspace(0, 0.5 * np.sqrt(2), nb + 1); rb = np.digitize(FR.ravel(), edges) - 1
acc = {k: np.zeros((H, W)) for k in ['rgb', 'lw']}
ax_acc = {k: [np.zeros(W), np.zeros(H)] for k in ['rgb', 'lw']}
per = {k: [np.zeros(40), np.zeros(40), np.zeros(2), np.zeros(2), np.zeros(8), np.zeros(8)] for k in ['rgb', 'lw']}
n = 0
for i in range(1, 218):
    rgb = np.load(f'{L}/data/f{i:04d}/rgb.npy').astype(np.float64); lw = np.load(f'{L}/data/f{i:04d}/lwir.npy')
    g = rgb.mean(2); t = M.thermal_scalar(lw).astype(np.float64)
    for k, im in [('rgb', g), ('lw', t)]:
        x = im - im.mean(); x = x / (x.std() + 1e-9)        # unit-variance per frame so frames weigh equally
        acc[k] += np.abs(np.fft.fft2(x * win2)) ** 2
        ax_acc[k][0] += (np.abs(np.fft.fft(x * wx, axis=1)) ** 2).mean(0)   # spectrum along x (columns)
        ax_acc[k][1] += (np.abs(np.fft.fft(x * wy, axis=0)) ** 2).mean(1)   # along y
        # periodic interpolation pattern: mean |2nd difference| by x mod 40 / y mod 2, and by mod 8 (JPEG)
        d2x = np.abs(x[:, 2:] - 2 * x[:, 1:-1] + x[:, :-2]).mean(0); d2y = np.abs(x[2:] - 2 * x[1:-1] + x[:-2]).mean(1)
        cx = np.arange(1, W - 1); cy = np.arange(1, H - 1)
        per[k][0] += np.bincount(cx % 40, d2x, 40); per[k][1] += np.bincount(cx % 40, minlength=40)
        per[k][2] += np.bincount(cy % 2, d2y, 2); per[k][3] += np.bincount(cy % 2, minlength=2)
        per[k][4] += np.bincount(cx % 8, d2x, 8); per[k][5] += np.bincount(cx % 8, minlength=8)
    n += 1
res = {}
for k in acc:
    S = acc[k] / n
    rad = np.bincount(rb, S.ravel(), nb) / np.maximum(np.bincount(rb, minlength=nb), 1)
    res[k] = dict(S2=S, rad=rad, sx=ax_acc[k][0] / n, sy=ax_acc[k][1] / n,
                  px40=per[k][0] / per[k][1], py2=per[k][2] / per[k][3], px8=per[k][4] / per[k][5])
np.savez('/tmp/revE_const/spectra.npz', edges=edges, fx=fx, fy=fy,
         **{f'{k}_{q}': v for k in res for q, v in res[k].items()})
print('done', n)
