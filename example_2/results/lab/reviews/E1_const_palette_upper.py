# Referee: upper (orange->yellow->white) leg of the thermal palette by session, per-frame rendering marker (item 5).
import numpy as np, collections
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L = '/lab'; rng = np.random.default_rng(0); out = []
sess = [('morning', range(1, 76)), ('noon', range(76, 159)), ('afternoon', range(159, 218))]
fig, axs = plt.subplots(1, 2, figsize=(13, 4.5))
for (nm, ids), col in zip(sess, ['b', 'k', 'r']):
    S = []; marker = []
    for i in ids:
        lw = np.load(f'{L}/data/f{i:04d}/lwir.npy').reshape(-1, 3).astype(int); R, G, B = lw.T
        m = (G >= 40) & (G <= 60); marker.append(np.median(R[m]) if m.sum() > 50 else np.nan)
        S.append(lw[rng.choice(len(lw), 30000, replace=False)])
    S = np.concatenate(S); R, G, B = S.T; T = R + G + B * np.clip((G - 160) / 60, 0, 1)
    mk = np.array(marker); out.append(f'{nm}: per-frame median R of pixels with 40<=G<=60: min {np.nanmin(mk):.0f} median {np.nanmedian(mk):.0f} max {np.nanmax(mk):.0f}')
    gc = []; mb = []; mr = []; mt = []
    out.append(f'  {nm} by G bin: G-range, frac of px, median R, median B, median scalar')
    for a in range(0, 260, 20):
        m = (G >= a) & (G < a + 20)
        if m.sum() > 20:
            gc.append(a + 10); mr.append(np.median(R[m])); mb.append(np.median(B[m])); mt.append(np.median(T[m]))
            out.append(f'    G {a:3d}-{a+19:3d} {m.mean():.4f} R {mr[-1]:4.0f} B {mb[-1]:4.0f} scalar {mt[-1]:4.0f}')
    out.append(f'  median scalar increasing over G bins: {bool(np.all(np.diff(mt) > 0))}')
    axs[0].plot(gc, mb, col + '-o', label=f'{nm} median B'); axs[0].plot(gc, mr, col + ':', label=f'{nm} median R')
    axs[1].plot(gc, mt, col + '-o', label=nm)
for a in axs: a.axvline(160, color='0.5', ls='--'); a.axvline(220, color='0.5', ls='--'); a.set_xlabel('G (bin centre)'); a.legend(fontsize=7)
axs[0].set_title('B and R vs G (all pixels), gate of model.py at G=160..220'); axs[1].set_title('median lab scalar vs G')
plt.tight_layout(); plt.savefig(f'{L}/reviews/E1_const_palette_upper.png', dpi=80)
print('\n'.join(out)); open('/tmp/revE_const/palette_upper.txt', 'w').write('\n'.join(out))
