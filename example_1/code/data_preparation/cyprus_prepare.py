"""Cyprus adapter, step 1: turn the raw dataset into generic units (organiser only).
Output: <OUT>/<split>/<uid>/<image>.npy (uint16), <image>.json (whitelisted metadata), <image>_target.npz
(mc_mask, region_mask, mc[N,3]=y,x,area_px), plus <OUT>/units.json (uid -> group/patient; organiser only)."""
import sys, os, csv, json, struct, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage
from skimage.morphology import convex_hull_image
from multiprocessing import Pool
C = "/home/user/medical_data/cyprus"; ROOT = C + "/extracted/Dataset_v3"; OUT = C + "/prepared"
INV = {(r['group'], r['patient'], r['view']): r for r in csv.DictReader(open(C + "/inventory/inventory.csv"))}
AL = {(r['group'], r['patient'], r['view']): r for r in csv.DictReader(open(C + "/inventory/alignment_ncc.csv"))}
VIEWS = ("CC_recent", "CC_prior", "MLO_recent", "MLO_prior")
def shift(k):
    r = AL[k]; s1, s2 = eval(r['s1']), eval(r['s2'])
    return s1 if (s1 == s2 or float(r['c1']) >= float(r['c2'])) else s2
def dicom(path, shape):
    d = open(path, "rb").read(); i = d.find(b'\xe0\x7f\x10\x00OW'); n = struct.unpack("<I", d[i+8:i+12])[0]
    return np.frombuffer(d[i+12:i+12+n], dtype="<u2")[:shape[0]*shape[1]].reshape(shape).copy()
def unit(job):
    grp, pid, split, uid = job
    files = {x.lower(): x for x in os.listdir(f"{ROOT}/{grp}/{pid}")}
    os.makedirs(f"{OUT}/{split}/{uid}", exist_ok=True); stats = []
    for v in VIEWS:
        k = (grp, str(pid), v); inv = INV[k]
        Y = np.array(Image.open(f"{ROOT}/{grp}/{pid}/" + files[f"{v}_gt.jpg".lower()]).convert("YCbCr")).astype(np.int16)
        a = dicom(f"{ROOT}/{grp}/{pid}/" + files[f"{v}.dcm".lower()], Y.shape[:2])
        cb, cr = Y[..., 1] - 128, Y[..., 2] - 128
        red = (cr >= 14) & (cb <= 8); blue = (cb >= 20) & (cr <= 4)
        dy, dx = shift(k)
        # breast mask on the DICOM (drop viewer rulers outside the breast)
        af = a.astype(np.float32)
        t = 0.5 * (np.median(af[af <= np.percentile(af, 10)]) + np.median(af[af >= np.percentile(af, 60)]))
        bl, bn = ndimage.label(ndimage.binary_opening(af > t, iterations=3))
        breast = bl == (1 + int(np.argmax(ndimage.sum(np.ones_like(af), bl, range(1, bn + 1)))))
        breast = ndimage.binary_dilation(ndimage.binary_fill_holes(breast), iterations=15)
        # shift GT content onto the DICOM grid: DICOM(y,x) <- GT(y+dy, x+dx)
        mv = lambda m: np.roll(np.roll(m, -dy, 0), -dx, 1)
        red, blue = mv(red), mv(blue)
        lab, n = ndimage.label(ndimage.binary_dilation(red, iterations=2))
        mc_mask = np.zeros(red.shape, bool); mcs = []
        for i, sl in enumerate(ndimage.find_objects(lab), 1):
            comp = (lab[sl] == i) & red[sl]
            if not comp.any(): continue
            cy, cx = ndimage.center_of_mass(comp); y, x = sl[0].start + cy, sl[1].start + cx
            if not breast[min(int(y), a.shape[0]-1), min(int(x), a.shape[1]-1)]: continue
            mc_mask[sl] |= comp; mcs.append([round(y, 2), round(x, 2), int(comp.sum())])
        rl, rn = ndimage.label(ndimage.binary_closing(ndimage.binary_dilation(blue, iterations=2), iterations=6))
        region = np.zeros(blue.shape, bool)
        for i, sl in enumerate(ndimage.find_objects(rl), 1):
            comp = rl[sl] == i
            if comp.sum() >= 200: region[sl] |= convex_hull_image(comp)
        ps = float(inv['pixel_spacing'].split('\\')[0])
        np.save(f"{OUT}/{split}/{uid}/{v}.npy", a)
        json.dump({"pixel_size_mm": ps, "view": v.split("_")[0], "round": v.split("_")[1], "rows": a.shape[0], "cols": a.shape[1]},
                  open(f"{OUT}/{split}/{uid}/{v}.json", "w"))
        np.savez_compressed(f"{OUT}/{split}/{uid}/{v}_target.npz", mc_mask=mc_mask, region_mask=region,
                            mc=np.array(mcs, dtype=np.float64).reshape(-1, 3))
        stats.append((len(mcs), int(ndimage.label(region)[1])))
    return uid, stats
if __name__ == "__main__":
    sp = json.load(open(C + "/split.json"))["split"]; jobs = []; units = {}
    for split, pre in (("observation", "obs"), ("validation", "val"), ("test", "tst")):
        ids = [("Normal_cases", p) for p in sp["Normal_cases"][split]] + [("Suspicious_cases", p) for p in sp["Suspicious_cases"][split]]
        # deterministic interleave so ids do not reveal the group
        import random; random.Random(f"uids-{split}").shuffle(ids)
        for j, (g, p) in enumerate(ids, 1):
            uid = f"{pre}{j:02d}"; units[uid] = {"group": g, "patient": p, "split": split}; jobs.append((g, p, split, uid))
    os.makedirs(OUT, exist_ok=True); json.dump(units, open(OUT + "/units.json", "w"), indent=1)
    with Pool(5) as pool: res = pool.map(unit, jobs)
    tot = {}
    for uid, st in res:
        s = units[uid]["split"]; t = tot.setdefault(s, [0, 0]); t[0] += sum(x[0] for x in st); t[1] += sum(x[1] for x in st if True)
    print("MC objects / region components (all rounds) per split:", tot)
