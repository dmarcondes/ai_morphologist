"""P2 noise review (round 2): shared helpers. Run every P2_noise_* script with `python3 -B` from the lab root.
The lab front end functions (field, breast_mask, level_sigma, down2, anamorphosis, _fit and the module constants) are
taken verbatim from operators/final/detect.py by parsing its source (no import of morpho/body, so no numba cache write)."""
import ast, json, numpy as np
from scipy import ndimage as ndi

D = 'data'; O = 'organiser_runs/round_2/outputs'; OUT = '/tmp/p2/noise'
FALSE = [('w13', 'CC_recent', 3089, 56), ('w17', 'MLO_recent', 1501, 1854),
         ('w02', 'MLO_recent', 225, 481), ('w09', 'CC_recent', 1812, 1464)]
CMP = [('w11', 'CC_recent'), ('w03', 'CC_recent'), ('w15', 'MLO_recent'), ('w27', 'CC_recent')]

_src = open('operators/final/detect.py').read()
_tree = ast.parse(_src)
_keep = {'field', 'breast_mask', 'level_sigma', 'down2', 'disc', 'anamorphosis', '_fit'}
_nodes = [n for n in _tree.body if (isinstance(n, ast.FunctionDef) and n.name in _keep) or
          (isinstance(n, ast.Assign) and all(isinstance(t, ast.Name) and t.id.isupper() for t in n.targets))]
LAB = {'np': np, 'ndi': ndi}
exec(compile(ast.Module(body=_nodes, type_ignores=[]), 'detect.py(extract)', 'exec'), LAB)


def load(w, im):
    a = np.load(f'{D}/{w}/{im}.npy')
    px = float(json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm'])
    return a, px


def lab_J0(a, px):
    """Octave-0 J exactly as detect.grains: field crop -> breast mask -> grid-aligned bbox (q=16) -> anamorphosis(erode=30).
    Returns J (float32, on the crop), mm (breast mask on the crop), (oy, ox) offset of the crop in a, field (r0,r1,c0,c1),
    and the sigma(g) curve."""
    r0, r1, c0, c1 = LAB['field'](a)
    af = a[r0:r1, c0:c1].astype(np.float32)
    m = LAB['breast_mask'](af, px); ys, xs = np.nonzero(m)
    q = 2**LAB['N_OCT']
    y0, y1 = LAB['_fit'](ys.min(), ys.max()+1, af.shape[0], q); x0, x1 = LAB['_fit'](xs.min(), xs.max()+1, af.shape[1], q)
    c = af[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    del af, m
    J, S, an = LAB['anamorphosis'](c, mm, erode=30)
    del S
    return J, mm, (r0+y0, c0+x0), (r0, r1, c0, c1), an


def lab_mask_full(a, px):
    """lab breast mask (FINE_MASK) on the field crop, pasted into a full-size bool array; also the field."""
    r0, r1, c0, c1 = LAB['field'](a)
    m = np.zeros(a.shape, bool)
    m[r0:r1, c0:c1] = LAB['breast_mask'](a[r0:r1, c0:c1].astype(np.float32), px)
    return m, (r0, r1, c0, c1)


def chest_side(m, fld):
    """'L' if the breast touches the left field column more than the right one, else 'R'."""
    r0, r1, c0, c1 = fld
    return 'L' if m[r0:r1, c0].sum() >= m[r0:r1, c1-1].sum() else 'R'


def dist_maps(m, fld, px):
    """distance (mm) to the skin line (EDT of the mask, field borders not counted as skin: edge padding as in detect),
    to the chest-wall field column, and to the nearer of the top/bottom field rows. Full size float32 arrays."""
    dsk = ndi.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1].astype(np.float32)*px
    r0, r1, c0, c1 = fld; H, W = m.shape
    xx = np.arange(W, dtype=np.float32); yy = np.arange(H, dtype=np.float32)
    dcw = (xx-c0 if chest_side(m, fld) == 'L' else (c1-1)-xx)*px
    dtb = np.minimum(yy-r0, (r1-1)-yy)*px
    return dsk, dcw, dtb


def false_region(w, im, cy, cx):
    """label of the answered operator region containing (or nearest to) the centre; answers (score >= thr) inside it."""
    o = np.load(f'{O}/{w}/{im}.npz'); L = o['region_labels']; rs = o['region_scores']; rt = float(o['region_threshold'])
    thr = float(o['mc_threshold'])
    ans = [i+1 for i in range(len(rs)) if rs[i] >= rt]
    l = int(L[cy, cx])
    if l not in ans:
        yy, xx = np.nonzero(np.isin(L, ans)); k = np.argmin((yy-cy)**2+(xx-cx)**2); l = int(L[yy[k], xx[k]])
    mc = o['mc']; a = mc[mc[:, 2] >= thr]
    inn = a[L[a[:, 0].astype(int), a[:, 1].astype(int)] == l]
    return l, L == l, inn, thr, o
