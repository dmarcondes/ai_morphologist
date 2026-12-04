# E_tiny_sheets.py (reviewer E): visual sheets of tiny strokes, controls and 0.3-0.5 mm reference. -> /tmp/reviewE/tiny/sheet_*.png/.csv
import numpy as np, pandas as pd
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
D = '/lab/data'; OUT = '/tmp/reviewE/tiny'
HW = 20; Z = 4; CS = (2*HW+1)*Z; GAPP = 2; GAPC = 4; HDR = 14; NCOL = 6
S = pd.read_csv(f'{OUT}/strokes.csv'); C = pd.read_csv(f'{OUT}/controls.csv')
S = S[(S.y >= HW+1) & (S.x >= HW+1)]
cache = {}


def load(w, im):
    if (w, im) not in cache:
        if len(cache) > 6: cache.clear()
        T = np.load(f'{D}/{w}/{im}_target.npz'); t = T['mc_mask'] > 0
        sl, _ = ndi.label(t, structure=np.ones((3, 3)))
        cache[(w, im)] = (np.load(f'{D}/{w}/{im}.npy').astype(np.float32), t, sl)
    return cache[(w, im)]


def outline(m):
    mz = np.kron(m, np.ones((Z, Z), bool)); return ndi.binary_dilation(mz) & ~mz


def tile(w, im, lab, cy, cx, dy=0, dx=0):
    a, t, sl = load(w, im); H, Wd = a.shape
    yc, xc = int(round(cy)), int(round(cx))
    y0, x0 = yc-HW, xc-HW
    if y0 < 0 or x0 < 0 or y0+2*HW+1 > H or x0+2*HW+1 > Wd: return None
    cr = a[y0:y0+2*HW+1, x0:x0+2*HW+1]; lo, hi = np.percentile(cr, [1, 99.5])
    g = np.clip((cr-lo)/max(hi-lo, 1e-6), 0, 1); g = (255*np.kron(g, np.ones((Z, Z)))).astype(np.uint8)
    me = np.roll(np.roll(sl == lab, dy, 0), dx, 1)[y0:y0+2*HW+1, x0:x0+2*HW+1]   # stroke footprint (displaced for controls)
    oth = t[y0:y0+2*HW+1, x0:x0+2*HW+1] & ~me
    L = np.stack([g]*3, -1); R = L.copy()
    R[outline(oth)] = (255, 220, 0); R[outline(me)] = (255, 0, 0)
    return L, R


def sheet(items, name):
    n = len(items); nr = (n+NCOL-1)//NCOL; Wt = NCOL*(2*CS+GAPP)+(NCOL-1)*GAPC
    img = Image.new('RGB', (Wt, nr*(CS+HDR)+(nr-1)*GAPC), (40, 40, 40)); dr = ImageDraw.Draw(img)
    for i, (L, R, lbl) in enumerate(items):
        r, c = divmod(i, NCOL); X = c*(2*CS+GAPP+GAPC); Y = r*(CS+HDR+GAPC)
        dr.text((X+2, Y+1), lbl, fill=(255, 255, 255))
        img.paste(Image.fromarray(L), (X, Y+HDR)); img.paste(Image.fromarray(R), (X+CS+GAPP, Y+HDR))
    img.save(f'{OUT}/{name}.png'); print(name, img.size)


def make(df, nsel, name, ctl=False, seed=1):
    df = df.sample(frac=1, random_state=seed); items, rec = [], []
    for _, s in df.iterrows():
        if ctl:
            src = S0.set_index(['w', 'im', 'lab']).loc[(s.w, s.im, s.lab)]
            tl = tile(s.w, s.im, s.lab, src.y + s.dy, src.x + s.dx, int(s.dy), int(s.dx)); area, inr = src.area, src.inreg_any
        else:
            tl = tile(s.w, s.im, s.lab, s.y, s.x); area, inr = s.area, s.inreg_any
        if tl is None: continue
        i = len(items); st = s.t7loc_r3
        items.append((tl[0], tl[1], f'{i}  a={int(area)}  t={st:.1f}'))
        rec.append(dict(index=i, woman=s.w, image=s.im, y=s.y, x=s.x, area=int(area), inside_region=int(inr) if not ctl else 0,
                        control_of_stroke_area=int(area) if ctl else '', dy=int(s.dy) if ctl else 0, dx=int(s.dx) if ctl else 0, t7loc_r3=st))
        if len(items) == nsel: break
    sheet(items, name); pd.DataFrame(rec).to_csv(f'{OUT}/{name}.csv', index=False)


S0 = pd.read_csv(f'{OUT}/strokes.csv'); S0['diam'] = S0.diam
tiny = S[S.diam < 0.2]
make(tiny[(tiny.recent == 1) & (tiny.inreg_any == 1)], 48, 'sheet_a_tiny_inside')
make(tiny[~((tiny.recent == 1) & (tiny.inreg_any == 1))], 48, 'sheet_b_tiny_outside')
Ct = C.merge(S0[['w', 'im', 'lab', 'diam']], on=['w', 'im', 'lab']); Ct = Ct[Ct.diam < 0.2]
make(Ct, 48, 'sheet_c_controls', ctl=True)
ref = S[(S.diam >= 0.3) & (S.diam < 0.5)]
make(ref, 24, 'sheet_d_ref_03_05')
