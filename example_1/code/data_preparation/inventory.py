"""Organiser-only inventory of the Cyprus MC dataset: DICOM header facts, mark counts, overlay alignment."""
import sys, os, struct, json, csv, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage
ROOT = sys.argv[1]; OUT = sys.argv[2]
def elems(d):
    """Minimal explicit-VR little-endian walk over the dataset (stops at pixel data)."""
    i = 132 if d[128:132] == b"DICM" else 0; out = {}
    while i + 8 <= len(d):
        g, e = struct.unpack("<HH", d[i:i+4]); vr = d[i+4:i+6]
        if vr in (b"OB", b"OW", b"OF", b"SQ", b"UT", b"UN"):
            ln = struct.unpack("<I", d[i+8:i+12])[0]; hdr = 12
        else:
            ln = struct.unpack("<H", d[i+6:i+8])[0]; hdr = 8
        if (g, e) == (0x7FE0, 0x0010): out[(g, e)] = (i + hdr, ln); break
        if ln == 0xFFFFFFFF:  # undefined-length sequence: skip to its delimiter
            j = d.find(b"\xfe\xff\xdd\xe0", i + hdr); i = j + 8; continue
        out[(g, e)] = (vr, d[i+hdr:i+hdr+ln]); i += hdr + ln
    return out
def txt(v): return v[1].decode(errors="replace").strip("\x00 ") if v else ""
def us(v): return struct.unpack("<H", v[1][:2])[0] if v else None
def patient(args):
    grp, pid = args; rows = []
    if True:
        for view in ("CC_prior", "CC_recent", "MLO_prior", "MLO_recent"):
            files = {x.lower(): x for x in os.listdir(f"{ROOT}/{grp}/{pid}")}
            f = f"{ROOT}/{grp}/{pid}/" + files[f"{view}.dcm".lower()]; d = open(f, "rb").read(); el = elems(d)
            R, C, BA, BS = us(el.get((0x28, 0x10))), us(el.get((0x28, 0x11))), us(el.get((0x28, 0x100))), us(el.get((0x28, 0x101)))
            off, ln = el[(0x7FE0, 0x0010)]
            a = np.frombuffer(d[off:off+ln], dtype="<u2" if BA == 16 else "u1")[:R*C].reshape(R, C).astype(np.float32)
            G = np.array(Image.open(f"{ROOT}/{grp}/{pid}/" + files[f"{view}_gt.jpg".lower()]).convert("RGB")).astype(np.int16)
            r, g, b = G[..., 0], G[..., 1], G[..., 2]
            red = (r > 150) & (g < 100) & (b < 100); blue = (b > 150) & (r < 100) & (g < 100)
            nred = ndimage.label(ndimage.binary_dilation(red, iterations=2))[1]
            nblue = ndimage.label(ndimage.binary_dilation(blue, iterations=3))[1]
            # alignment: correlate DICOM with the GT's gray content on a 1/8 grid, search integer shifts
            gray = G.mean(-1)[::8, ::8]; dd = a[::8, ::8]
            def nc(x, y):
                x = x - x.mean(); y = y - y.mean(); return float((x*y).sum() / np.sqrt((x*x).sum()*(y*y).sum() + 1e-9))
            best = (-2, 0, 0)
            if gray.shape == dd.shape:
                for sy in range(-3, 4):
                    for sx in range(-3, 4):
                        c = nc(np.roll(np.roll(dd, sy, 0), sx, 1), gray)
                        if c > best[0]: best = (c, sy, sx)
            rows.append(dict(group=grp, patient=int(pid), view=view, manufacturer=txt(el.get((0x8, 0x70))),
                model=txt(el.get((0x8, 0x1090))), rows=R, cols=C, bits_alloc=BA, bits_stored=BS,
                pixel_spacing=txt(el.get((0x28, 0x30))) or txt(el.get((0x18, 0x1164))),
                acq_date=txt(el.get((0x8, 0x22))) or txt(el.get((0x8, 0x20))),
                gt_shape="x".join(map(str, G.shape[:2])), red_marks=nred, blue_regions=nblue,
                align_corr=round(best[0], 3), align_shift_px=(best[1]*8, best[2]*8)))
    return rows
if __name__ == "__main__":
    from multiprocessing import Pool
    jobs = [(g, p) for g in ("Normal_cases", "Suspicious_cases") for p in sorted(os.listdir(f"{ROOT}/{g}"), key=int) if p.isdigit()]
    with Pool(6) as pool: rows = [r for rs in pool.map(patient, jobs) for r in rs]
    with open(f"{OUT}/inventory.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("rows", len(rows))
