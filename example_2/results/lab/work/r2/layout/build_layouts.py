"""Build work/r2/layout/layouts.pkl from referee P's session maps (work/r2/layout/out/maps.pkl, produced by
P1_map_s1_pairs.py + P1_map_s1_build.py) and the boxes in data/.  Analysis instrument only (uses targets).

The pickle holds only plain Python types and numpy arrays, so layout_tools.py needs nothing but numpy.
Run:  python3 work/r2/layout/build_layouts.py
"""
import json
import pickle
import collections
import numpy as np

LAB = '/lab'
HERE = f'{LAB}/work/r2/layout'
SESS = ['morning', 'noon', 'afternoon']
H, W = 512, 640
AP_AT_RATIO = 0.45  # same constant as P1_map_lib (median AP size / median AT size)


def sid(s, i):
    return 100 * (SESS.index(s) + 1) + int(i)


def main():
    M = pickle.load(open(f'{HERE}/out/maps.pkl', 'rb'))
    frames, sites = {}, {}
    for n in range(1, 218):
        k = f'f{n:04d}'
        t = np.load(f'{LAB}/data/{k}/frame_target.npz', allow_pickle=True)
        b = t['boxes'].astype(float).reshape(-1, 4)
        cls = np.array([str(c) for c in t['classes']])
        sess = json.load(open(f'{LAB}/data/{k}/frame.json'))['time_of_day']
        size = np.sqrt(np.maximum(b[:, 2] - b[:, 0], 1) * np.maximum(b[:, 3] - b[:, 1], 1))
        at = np.array([c.startswith('at') for c in cls], bool)
        med_box = float(np.median(size[at])) if at.any() else (float(np.median(size)) / AP_AT_RATIO if len(size) else np.nan)
        m = M[sess]
        reg = k in m['G']
        fr = dict(sess=sess, boxes=b, classes=cls, size=size, registered=reg, how=m['how'].get(k, ''),
                  medAT_boxes=med_box, hasAT=bool(at.any()))
        if reg:
            a, c = m['G'][k]  # frame px (x+iy) -> map
            fr['G'] = (complex(a), complex(c))
            fr['scale'] = 1.0 / abs(a)  # px per map unit (= predicted AT box size, map unit = median AT size)
            fr['box_sites'] = np.array([sid(sess, q) if q >= 0 else -1 for q in m['assign'][k]], int)
        else:
            fr['G'] = None
            fr['scale'] = np.nan
            fr['box_sites'] = -np.ones(len(b), int)
        frames[k] = fr
    # per-site statistics
    for s in SESS:
        m = M[s]
        Ks = [k for k in sorted(frames) if frames[k]['sess'] == s and frames[k]['registered']]
        for i, z in enumerate(m['sites']):
            q = sid(s, i)
            boxed_in, cl, rel, sz = [], [], [], []
            n_view0 = n_view_half = 0
            for k in Ks:
                f = frames[k]
                a, c = f['G']
                p = (z - c) / a
                x, y = p.real, p.imag
                if -0.5 <= x <= W - 0.5 and -0.5 <= y <= H - 0.5:
                    n_view0 += 1
                    mg = 0.5 * f['scale']
                    if mg - 0.5 <= x <= W - 0.5 - mg and mg - 0.5 <= y <= H - 0.5 - mg:
                        n_view_half += 1
                hit = np.where(f['box_sites'] == q)[0]
                for bi in hit:
                    boxed_in.append(k); cl.append(str(f['classes'][bi]))
                    rel.append(f['size'][bi] / f['scale']); sz.append(f['size'][bi])
            cc = collections.Counter(cl)
            maj = str(cc.most_common(1)[0][0]) if cc else ''
            sites[q] = dict(sess=s, index=i, label=f'{s}:{i}', map_xy=(float(z.real), float(z.imag)),
                            cls=maj, cls_counts=dict(cc), cls_consistency=cc[maj] / len(cl) if cl else np.nan,
                            n_boxed=len(set(boxed_in)), boxed_frames=sorted(set(boxed_in)),
                            rel_size=float(np.median(rel)) if rel else np.nan,
                            n_view=n_view0, n_view_halfAT=n_view_half)
    # session nearest-neighbour spacing (map / AT units)
    nn = {}
    for s in SESS:
        z = np.array([complex(*sites[q]['map_xy']) for q in sorted(sites) if sites[q]['sess'] == s])
        z2 = np.array([complex(*sites[q]['map_xy']) for q in sorted(sites) if sites[q]['sess'] == s and sites[q]['n_boxed'] >= 2])
        out = {}
        for name, zz in (('all', z), ('boxed>=2', z2)):
            D = np.abs(zz[:, None] - zz[None]); np.fill_diagonal(D, np.inf)
            out[name] = float(np.median(D.min(1)))
        nn[s] = out
    L = dict(frames=frames, sites=sites, nn_spacing=nn, H=H, W=W, sessions=SESS,
             note='site id = 100*(session index+1) + P site index (morning=1xx, noon=2xx, afternoon=3xx); '
                  'map units = median projected AT box size; G maps frame px (x+iy) -> map: z_map = a*z + c')
    pickle.dump(L, open(f'{HERE}/layouts.pkl', 'wb'))
    for s in SESS:
        ks = [k for k in frames if frames[k]['sess'] == s]
        print(s, 'frames', len(ks), 'registered', sum(frames[k]['registered'] for k in ks),
              'sites', sum(1 for q in sites.values() if q['sess'] == s), 'NN spacing', nn[s])


if __name__ == '__main__':
    main()
