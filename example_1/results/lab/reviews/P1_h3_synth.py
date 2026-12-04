"""P1_h3 synthetic validation of the edge-width measurement (writes /tmp/rp/h3/synth.csv).
Objects on a flat background (level 2000) of a 201x201 image:
  sharp discs of diameter 2,4,8,16,32 px (anti-aliased step edge, 8x supersampling) blurred by Gaussian sigma=1.0 px;
  Gaussian blobs sigma = 2, 4, 8 px.
White Gaussian noise of sd 60 (gives measured n ~ 50-60, the order of the n measured on the real images).
Amplitudes 600 and 1500 (h/n ~ 10 and ~ 25, typical of real particles). 30 noise realisations per case, plus a
noise-free one; object centred at a random sub-pixel offset; particle position given = rounded centre."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from P1_h3_common import measure

OUT = '/tmp/rp/h3'
N = 201; SS = 8


def disc_img(D, cy, cx):
    f = (np.arange(N * SS) + 0.5) / SS - 0.5
    Y, X = np.meshgrid(f, f, indexing='ij')
    m = ((Y - cy) ** 2 + (X - cx) ** 2 <= (D / 2) ** 2).astype(np.float64)
    return m.reshape(N, SS, N, SS).mean(axis=(1, 3))


def blob_img(s, cy, cx):
    Y, X = np.mgrid[:N, :N].astype(float)
    return np.exp(-((Y - cy) ** 2 + (X - cx) ** 2) / (2 * s * s))


def main():
    rng = np.random.default_rng(1)
    rows = []
    cases = [('disc', D) for D in (2, 4, 8, 16, 32)] + [('blob', s) for s in (2, 4, 8)]
    for kind, size in cases:
        for A in (600.0, 1500.0):
            for rep in range(31):
                cy, cx = 100 + rng.uniform(-0.5, 0.5, 2)
                if kind == 'disc':
                    obj = ndi.gaussian_filter(disc_img(size, cy, cx), 1.0)
                else:
                    obj = blob_img(size, cy, cx)
                obj = obj / obj.max()           # peak amplitude A (after blur) so contrasts are comparable
                img = 2000.0 + A * obj
                if rep > 0:
                    img = img + rng.normal(0, 60.0, img.shape)
                o = measure(img, 100, 100)
                rows.append((kind, size, A, rep, o['w'], o['h'], o['n'], o['hn'], o['e'], o['e'] / o['w'],
                             o['area'], o['elong']))
    import csv
    with open(f'{OUT}/synth.csv', 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['kind', 'size', 'amp', 'rep', 'w', 'h', 'n', 'hn', 'e', 'e_over_w', 'area', 'elong'])
        wr.writerows(rows)
    # summary
    import collections
    g = collections.defaultdict(list)
    for r in rows:
        g[(r[0], r[1], r[2], r[3] == 0)].append(r)
    print('kind size amp | noise-free: w e | noisy (30): median w [range], e median [IQR], h/n median')
    for kind, size in cases:
        for A in (600.0, 1500.0):
            nf = g[(kind, size, A, True)][0]
            nz = np.array([[r[4], r[8], r[7]] for r in g[(kind, size, A, False)]])
            q = np.percentile(nz[:, 1], [25, 50, 75])
            print(f'{kind} {size} {A:.0f} | {nf[4]} {nf[8]:.2f} | w {np.median(nz[:,0]):.0f} [{nz[:,0].min():.0f}-{nz[:,0].max():.0f}]'
                  f' e {q[1]:.2f} [{q[0]:.2f}-{q[2]:.2f}] h/n {np.median(nz[:,2]):.1f}')


if __name__ == '__main__':
    main()
