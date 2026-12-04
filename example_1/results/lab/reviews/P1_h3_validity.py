"""P1_h3: window-validity flags for each measured particle (-> /tmp/rp/h3/validity.csv).
off_image = the 145x145 measurement crop (+-72 px) leaves the image (reflect padding was used);
air_frac  = fraction of the 96x96 window around the particle at background level, background = pixels
            <= mode + 0.03 (p99 - mode), mode = most frequent value of the image (the air/padding level).
A window is 'clean' if not off_image and air_frac == 0. Defined from the image content only (not the labels),
motivated by the contact sheet of sharp unpainted particles, which was dominated by image-border/skin-line steps."""
import os, glob
import numpy as np
import pandas as pd

LAB = '/lab'; D = f'{LAB}/data'; OUT = '/tmp/rp/h3'


def main():
    df = pd.concat([pd.read_csv(f, usecols=['woman', 'image', 'y', 'x']) for f in sorted(glob.glob(f'{OUT}/parts_*.csv'))])
    rows = []
    for (w, im), g in df.groupby(['woman', 'image']):
        a = np.load(f'{D}/{w}/{im}.npy')
        H, W = a.shape
        sub = a[::4, ::4]
        mode = int(np.bincount(sub.ravel()).argmax()); p99 = float(np.percentile(sub, 99))
        thr = mode + 0.03 * (p99 - mode)
        for y, x in zip(g.y, g.x):
            off = int(y - 72 < 0 or x - 72 < 0 or y + 72 >= H or x + 72 >= W)
            win = a[max(y - 48, 0):min(y + 48, H), max(x - 48, 0):min(x + 48, W)]
            rows.append((w, im, y, x, off, float((win <= thr).mean())))
    pd.DataFrame(rows, columns=['woman', 'image', 'y', 'x', 'off_image', 'air_frac']).to_csv(f'{OUT}/validity.csv', index=False)


if __name__ == '__main__':
    main()
