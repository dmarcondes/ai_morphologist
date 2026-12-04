"""Organiser harness: convert each GT JPEG into targets in DICOM pixel coordinates.
red marks -> microcalcification components (centroid, area); blue outlines -> filled suspicious-region masks."""
import sys, os, csv, json, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy import ndimage
from multiprocessing import Pool
ROOT, INV, OUT = sys.argv[1:4]
AL = {(r['group'], r['patient'], r['view']): r for r in csv.DictReader(open(INV + "/alignment_ncc.csv"))}
def shift(k):
    r = AL[k]; s1, s2 = eval(r['s1']), eval(r['s2'])
    return s1 if (s1 == s2 or float(r['c1']) >= float(r['c2'])) else s2
def job(k):
    grp, pid, view = k
    files = {x.lower(): x for x in os.listdir(f"{ROOT}/{grp}/{pid}")}
    Y = np.array(Image.open(f"{ROOT}/{grp}/{pid}/" + files[f"{view}_gt.jpg".lower()]).convert("YCbCr")).astype(np.int16)
    cb, cr = Y[..., 1] - 128, Y[..., 2] - 128
    red = (cr >= 14) & (cb <= 8)            # chroma test survives JPEG 4:2:0 fading of small marks
    blue = (cb >= 20) & (cr <= 4)
    dy, dx = shift(k)                       # GT content at (y,x) corresponds to DICOM (y-dy, x-dx)
    lab, n = ndimage.label(ndimage.binary_dilation(red, iterations=2))
    mcs = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        comp = (lab[sl] == i) & red[sl]; a = int(comp.sum())
        cy, cx = ndimage.center_of_mass(comp)
        mcs.append(dict(y=round(sl[0].start + cy - dy, 1), x=round(sl[1].start + cx - dx, 1), area_px=a))
    # suspicious regions: close the blue ring, fill its interior
    from skimage.morphology import convex_hull_image
    ring = ndimage.binary_dilation(blue, iterations=2)
    bl, bn = ndimage.label(ndimage.binary_closing(ring, iterations=6))
    filled = np.zeros_like(blue)
    for i, sl in enumerate(ndimage.find_objects(bl), 1):
        comp = bl[sl] == i
        if comp.sum() < 200: continue          # stray blue pixels, not an outline
        filled[sl] |= convex_hull_image(comp)
    rl, rn = ndimage.label(filled); regs = []
    for i, sl in enumerate(ndimage.find_objects(rl), 1):
        m = rl[sl] == i; inner = int(m.sum() - (ring[sl] & m).sum())
        regs.append(dict(y0=sl[0].start - dy, y1=sl[0].stop - dy, x0=sl[1].start - dx, x1=sl[1].stop - dx,
                         area_px=int(m.sum()), interior_px=inner, closed=bool(inner > 0)))
    # drop marks outside the breast (viewer rulers/ticks burned into the screenshot)
    import struct
    d = open(f"{ROOT}/{grp}/{pid}/" + files[f"{view}.dcm".lower()], "rb").read()
    i = d.find(b'\xe0\x7f\x10\x00OW'); nb = struct.unpack("<I", d[i+8:i+12])[0]
    a = np.frombuffer(d[i+12:i+12+nb], dtype="<u2")[:Y.shape[0]*Y.shape[1]].reshape(Y.shape[:2]).astype(np.float32)
    t = 0.5 * (np.median(a[a <= np.percentile(a, 10)]) + np.median(a[a >= np.percentile(a, 60)]))
    bl_, bn_ = ndimage.label(ndimage.binary_opening(a > t, iterations=3))
    breast = bl_ == (1 + int(np.argmax(ndimage.sum(np.ones_like(a), bl_, range(1, bn_ + 1)))))
    breast = ndimage.binary_dilation(ndimage.binary_fill_holes(breast), iterations=15)
    kept = [m for m in mcs if breast[min(max(int(m['y']), 0), a.shape[0]-1), min(max(int(m['x']), 0), a.shape[1]-1)]]
    dropped = len(mcs) - len(kept); mcs = kept
    os.makedirs(f"{OUT}/{grp}/{pid}", exist_ok=True)
    np.save(f"{OUT}/{grp}/{pid}/{view}_suspicious_mask.npy", np.roll(np.roll(filled, -dy, 0), -dx, 1))
    json.dump(dict(group=grp, patient=pid, view=view, offset_applied=[-dy, -dx], microcalcifications=mcs, dropped_outside_breast=dropped,
                   suspicious_regions=regs), open(f"{OUT}/{grp}/{pid}/{view}_targets.json", "w"))
    return k, len(mcs), len(regs), dropped, [m['area_px'] for m in mcs]
if __name__ == "__main__":
    with Pool(6) as p: out = p.map(job, list(AL))
    areas = np.array([a for o in out for a in o[4]])
    print("images", len(out), "MC marks", int(sum(o[1] for o in out)), "suspicious regions", sum(o[2] for o in out), "marks dropped outside breast", sum(o[3] for o in out))
    print("MC mark area px: percentiles 1,5,25,50,75,95,99:", np.percentile(areas, [1, 5, 25, 50, 75, 95, 99]).round(1))
    pn = {}
    for (g, p, v), n, *_ in out: pn[(g, p)] = pn.get((g, p), 0) + n
    print("normal patients by #marks:", sorted(n for (g, p), n in pn.items() if g == "Normal_cases"))
