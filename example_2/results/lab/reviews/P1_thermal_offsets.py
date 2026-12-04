"""Task 5: per-frame registration offset of thermal blobs vs visible boxes, and a target-free estimator.
-> /tmp/revP/thermal/offsets.png, offsets.txt, offsets_frames.npz"""
import numpy as np, pickle, sys, os
from scipy import ndimage as ndi
import scipy.fft as sfft
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_thermal_palette import s_frame
L = '/lab'; O = '/tmp/revP/thermal'
R = pickle.load(open(f'{O}/targets.pkl', 'rb'))
VAR = sys.argv[1] if len(sys.argv) > 1 else 's_wide'
ZT = 4.0; MAXS = 15

def xcorr_shift(A, B, maxs=MAXS):
    """shift d (dy,dx) maximising sum_x A(x) B(x+d) (normalised maps), |d|<=maxs, parabolic sub-pixel refinement"""
    A = (A - A.mean()) / A.std(); B = (B - B.mean()) / B.std()
    C = np.real(sfft.ifft2(np.conj(sfft.fft2(A)) * sfft.fft2(B))) / A.size
    C = np.fft.fftshift(C); cy, cx = np.array(C.shape) // 2
    W = C[cy - maxs:cy + maxs + 1, cx - maxs:cx + maxs + 1]; j = np.unravel_index(np.argmax(W), W.shape)
    d = []
    for ax_, jj in ((0, j[0]), (1, j[1])):
        if 0 < jj < W.shape[ax_] - 1:
            if ax_ == 0: a, b, c = W[jj - 1, j[1]], W[jj, j[1]], W[jj + 1, j[1]]
            else: a, b, c = W[j[0], jj - 1], W[j[0], jj], W[j[0], jj + 1]
            den = a - 2 * b + c; d.append(jj - maxs + (0.5 * (a - c) / den if den != 0 else 0))
        else: d.append(jj - maxs)
    srt = np.sort(W.ravel()); return np.array(d), W.max(), (W.max() - np.median(W)) / (W.std() + 1e-9)

def estimators(i):
    rgb = np.load(f'{L}/data/f{i:04d}/rgb.npy').astype(float); lw = np.load(f'{L}/data/f{i:04d}/lwir.npy')
    Y = rgb @ np.array([.299, .587, .114]); s = s_frame(lw, i)
    out = {}
    # (a) gradient magnitude of rgb luminance vs of s, both at sigma 2
    gY = ndi.gaussian_gradient_magnitude(Y, 2.0); gS = ndi.gaussian_gradient_magnitude(s, 2.0)
    out['grad'] = xcorr_shift(np.log1p(gY / np.median(gY)), np.log1p(gS / np.median(gS)))
    # (b) |band-pass| (DoG 2-6 px) of luminance vs of s: object maps, sign-free
    bY = np.abs(ndi.gaussian_filter(Y, 2) - ndi.gaussian_filter(Y, 6)); bS = np.abs(ndi.gaussian_filter(s, 2) - ndi.gaussian_filter(s, 6))
    out['dog'] = xcorr_shift(bY, bS)
    return out

if __name__ == '__main__':
    frames = sorted(set(r['frame'] for r in R)); F = {}
    lines = [f'variant used for the target offsets: {VAR}; strong = |z|>{ZT}; offset = thermal blob centre - box centre (dy,dx) px']
    for i in frames:
        rr = [r for r in R if r['frame'] == i]
        st = [r for r in rr if abs(r[VAR]['z']) > ZT and np.isfinite(r[VAR]['dy'])]
        o = np.array([(r[VAR]['dy'], r[VAR]['dx']) for r in st]) if st else np.zeros((0, 2))
        med = np.median(o, 0) if len(o) else np.array([np.nan, np.nan])
        spread = np.median(np.hypot(*(o - med).T)) if len(o) else np.nan
        # leave-nothing-out "noise" reference: offsets of strong blobs are bounded by the search radius
        F[i] = dict(n=len(rr), nstrong=len(o), med=med, spread=spread, session=rr[0]['session'],
                    med_at=rr[0]['med_at'], med_side=np.median([r['side'] for r in rr]), off=o,
                    nhot=sum(r[VAR]['sign'] > 0 for r in st), ncold=sum(r[VAR]['sign'] < 0 for r in st))
    est = {}
    from multiprocessing import Pool
    with Pool(4) as p: E = p.map(estimators, frames)
    for i, e in zip(frames, E): est[i] = e
    ok = [i for i in frames if F[i]['nstrong'] >= 3]
    mag = np.array([np.hypot(*F[i]['med']) for i in ok]); spr = np.array([F[i]['spread'] for i in ok])
    lines.append(f'frames with >=3 strong targets: {len(ok)} / {len(frames)}')
    lines.append(f'|median offset| per frame: quantiles 10/25/50/75/90 = ' + ' / '.join(f'{q:.1f}' for q in np.percentile(mag, [10, 25, 50, 75, 90])))
    lines.append(f'within-frame spread (median |o_i - median|): quantiles 10/25/50/75/90 = ' + ' / '.join(f'{q:.1f}' for q in np.percentile(spr, [10, 25, 50, 75, 90])))
    lines.append(f'frames with spread < 0.5*|median|: {np.sum(spr < 0.5 * mag)} / {len(ok)};  spread < |median|: {np.sum(spr < mag)}')
    # control: what would offsets of blobs found at random places look like (bounded search radius gives non-zero offsets)
    cO = np.array([(r['ctrl_' + VAR]['dy'], r['ctrl_' + VAR]['dx']) for r in R if abs(r['ctrl_' + VAR]['z']) > ZT and np.isfinite(r['ctrl_' + VAR]['dy'])])
    lines.append(f'control (random places, strong blob found): n={len(cO)}, median |offset| {np.median(np.hypot(*cO.T)):.1f} px '
                 f'(targets strong: median |offset| {np.median(np.hypot(*np.vstack([F[i]["off"] for i in frames if F[i]["nstrong"]]).T)):.1f} px)')
    # within-frame commonality test: is spread smaller than when offsets are pooled across random frames of the same session?
    rng = np.random.default_rng(0); perm_spr = []
    allo = {s: np.vstack([F[i]['off'] for i in frames if F[i]['session'] == s and F[i]['nstrong']]) for s in ('morning', 'noon', 'afternoon')}
    for i in ok:
        pool = allo[F[i]['session']]; o = pool[rng.choice(len(pool), F[i]['nstrong'], replace=False)]
        perm_spr.append(np.median(np.hypot(*(o - np.median(o, 0)).T)))
    lines.append(f'spread if the same number of offsets were drawn at random from the session pool: median {np.median(perm_spr):.1f} '
                 f'(observed within-frame median {np.median(spr):.1f})')
    for s in ('morning', 'noon', 'afternoon'):
        oo = [i for i in ok if F[i]['session'] == s]
        if oo:
            M = np.array([F[i]['med'] for i in oo])
            lines.append(f'  {s}: {len(oo)} frames, median of frame offsets (dy,dx)=({np.median(M[:,0]):+.1f},{np.median(M[:,1]):+.1f}), '
                         f'median |offset| {np.median(np.hypot(*M.T)):.1f}, median spread {np.median([F[i]["spread"] for i in oo]):.1f}')
    lines.append('\nRuns of frames (frame: n strong / median (dy,dx) / spread):')
    for i in ok:
        lines.append(f'  f{i:04d} {F[i]["session"][:4]} n={F[i]["nstrong"]:2d} (hot {F[i]["nhot"]}, cold {F[i]["ncold"]}) med=({F[i]["med"][0]:+5.1f},{F[i]["med"][1]:+5.1f}) '
                     f'spread={F[i]["spread"]:4.1f}  est_grad=({est[i]["grad"][0][0]:+5.1f},{est[i]["grad"][0][1]:+5.1f}) pk={est[i]["grad"][2]:.1f}  '
                     f'est_dog=({est[i]["dog"][0][0]:+5.1f},{est[i]["dog"][0][1]:+5.1f}) pk={est[i]["dog"][2]:.1f}')
    for k in ('grad', 'dog'):
        err = np.array([np.hypot(*(est[i][k][0] - F[i]['med'])) for i in ok])
        zero = np.array([np.hypot(*F[i]['med']) for i in ok])
        lines.append(f'target-free estimator "{k}": error vs target-derived median offset: median {np.median(err):.1f} px, '
                     f'p75 {np.percentile(err,75):.1f}, share <2px {np.mean(err<2):.2f}, <3px {np.mean(err<3):.2f}  '
                     f'(error of assuming zero offset: median {np.median(zero):.1f}, share <2px {np.mean(zero<2):.2f}); '
                     f'restricted to frames with spread<|med|: median err {np.median(err[spr<mag]):.1f} vs zero {np.median(zero[spr<mag]):.1f}')
    txt = '\n'.join(lines); open(f'{O}/offsets_{VAR}.txt', 'w').write(txt + '\n'); print(txt)
    np.savez(f'{O}/offsets_frames_{VAR}.npz', frames=np.array(ok), med=np.array([F[i]['med'] for i in ok]), spread=spr,
             est_grad=np.array([est[i]['grad'][0] for i in ok]), est_dog=np.array([est[i]['dog'][0] for i in ok]))
    fig, ax = plt.subplots(3, 1, figsize=(14, 12))
    fr = np.array(ok); M = np.array([F[i]['med'] for i in ok])
    a = ax[0]
    a.errorbar(fr - .15, M[:, 0], yerr=spr, fmt='o', ms=3, label='dy (median of strong targets; bar = within-frame spread)')
    a.errorbar(fr + .15, M[:, 1], yerr=spr, fmt='s', ms=3, label='dx')
    a.plot(fr, [est[i]['grad'][0][0] for i in ok], 'b.', alpha=.4, ms=4, label='dy target-free (grad xcorr)')
    a.plot(fr, [est[i]['grad'][0][1] for i in ok], 'r.', alpha=.4, ms=4, label='dx target-free (grad xcorr)')
    a.axhline(0, color='k', lw=.5); a.axvline(75.5, color='gray'); a.axvline(158.5, color='gray'); a.legend(fontsize=7, ncol=2)
    a.set_xlabel('frame'); a.set_ylabel('px (thermal - visible)'); a.set_title(f'per-frame median offset of strong thermal blobs (|z|>{ZT}, {VAR})')
    a = ax[1]
    for i in ok:
        a.arrow(i, 0, 0, 0)
    a.quiver(fr, np.zeros(len(fr)), M[:, 1], -M[:, 0], angles='xy', scale_units='xy', scale=1, width=.0015)
    a.set_ylim(-14, 14); a.set_aspect('auto'); a.set_title('offset vectors (arrow: dx right, dy down shown as down) vs frame'); a.set_xlabel('frame')
    a = ax[2]
    sz = np.array([F[i]['med_at'] for i in ok]); c = {'morning': 'C0', 'noon': 'C1', 'afternoon': 'C2'}
    for s in c:
        m = np.array([F[i]['session'] == s for i in ok])
        a.scatter(sz[m], np.hypot(*M[m].T), c=c[s], s=12, label=f'{s} |offset|')
        a.scatter(sz[m], spr[m], c=c[s], s=12, marker='x', alpha=.6, label=f'{s} spread')
    a.set_xlabel("frame median AT box side (px)"); a.set_ylabel('px'); a.legend(fontsize=7); a.set_title('|median offset| (o) and within-frame spread (x) vs AT box size')
    plt.tight_layout(); fig.savefig(f'{O}/offsets.png' if VAR == 's_wide' else f'{O}/offsets_{VAR}.png', dpi=80)
