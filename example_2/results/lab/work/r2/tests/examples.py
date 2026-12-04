"""Contact sheet of the test sets for f0019, f0118, f0206 -> work/r2/tests/examples.png (+ zoom sheet examples_zoom.png)
usage: python3 work/r2/tests/examples.py"""
import os, sys
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import testsets as T

FIDS = ['f0019', 'f0118', 'f0206']
THERM = ['therm_arclen', 'therm_rank', 'therm_gauss', 'therm_arclen_inv', 'therm_const', 'therm_sat30', 'therm_q16']

def boxes_on(ax, boxes, col):
    for y0, x0, y1, x1 in boxes:
        ax.add_patch(Rectangle((x0 - .5, y0 - .5), x1 - x0 + 1, y1 - y0 + 1, fill=False, ec=col, lw=0.8))

def rects_on(ax, log, col):
    for L in log:
        y0, x0, y1, x1 = L['target']
        ax.add_patch(Rectangle((x0 - .5, y0 - .5), x1 - x0 + 1, y1 - y0 + 1, fill=False, ec=col, lw=0.5, ls=':'))

def main():
    ncol = 6 + len(THERM)
    fig, axs = plt.subplots(len(FIDS), ncol, figsize=(2.6 * ncol, 2.3 * len(FIDS)))
    for r, fid in enumerate(FIDS):
        rgb, lw, b, c, _ = T.make('dev', fid)
        fr, fl, fb, fc, fi = T.make('fewmine', fid)
        mr, ml, _, _, mi = T.make('minefree', fid)
        panels = [(rgb, 'original rgb', b, None), (lw, 'original lwir', b, None)]
        if fr is not None:
            panels += [(fr, 'fewmine rgb k=%d' % fi['k'], fb, None), (fl, 'fewmine lwir', fb, None)]
        else:
            panels += [(np.zeros_like(rgb), 'fewmine: skipped', [], None)] * 2
        panels += [(mr, 'minefree rgb', [], None), (ml, 'minefree lwir', [], None)]
        for s in THERM:
            panels.append((T.make(s, fid)[1], s, [], None))
        for k, (im, title, bx, _) in enumerate(panels):
            ax = axs[r, k]; ax.imshow(im, interpolation='nearest'); ax.set_xticks([]); ax.set_yticks([])
            ax.set_title('%s %s' % (fid, title) if k == 0 else title, fontsize=7)
            if len(bx): boxes_on(ax, bx, 'lime')
    fig.tight_layout(); fig.savefig(os.path.join(HERE, 'examples.png'), dpi=70); plt.close(fig)
    # zoom: full-resolution minefree/fewmine views with cover rectangles (to check seams)
    fig, axs = plt.subplots(len(FIDS), 4, figsize=(24, 5.2 * len(FIDS)))
    for r, fid in enumerate(FIDS):
        fr, fl, fb, fc, fi = T.make('fewmine', fid)
        mr, ml, _, _, mi = T.make('minefree', fid)
        for k, (im, t, log, bx) in enumerate([(fr, 'fewmine rgb', fi.get('cover', []), fb), (fl, 'fewmine lwir', fi.get('cover', []), fb),
                                               (mr, 'minefree rgb', [], []), (ml, 'minefree lwir', [], [])]):
            ax = axs[r, k]
            if im is None: ax.set_title('skipped'); continue
            ax.imshow(im, interpolation='nearest'); ax.set_title('%s %s' % (fid, t)); ax.set_xticks([]); ax.set_yticks([])
            if len(bx): boxes_on(ax, bx, 'lime')
    fig.tight_layout(); fig.savefig(os.path.join(HERE, 'examples_zoom.png'), dpi=60); plt.close(fig)

if __name__ == '__main__':
    main()
