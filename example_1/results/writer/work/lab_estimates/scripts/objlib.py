# objlib.py : the objects of an image for the studies of stage C (time, views). load(tag, w) -> dict image -> dict(
#   o (object rows, particles.objects), S, ib, T (body table), geo, px, c (place, px: seed, or centre of the extent of the main body), rad (mm),
#   P (nipple-frame coordinates of the place, mm), A (area mm2: filled extent of the
#   object's main body; 0 for an object without body), nb (bodies in the object), rho, phi (hollow), paint (seed within 4 px of paint: 1, else 0;
#   -1 when the image has no paint at all), inreg (seed inside a target region))
import sys, json, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/lab_writer/lab/operators/r2')
import detect, body, particles, temporal
from body import B
C = detect.C
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = ['w%02d' % i for i in range(1, 39)]


def load(tag, w, target=True):
    G = pickle.load(open(f'/lab_writer/lab/work/r2/gr_{tag}/{w}.pkl', 'rb')); out = {}
    for im in IM:
        gr, geo = G[im]; px = json.load(open(f'/lab_writer/data/{w}/{im}.json'))['pixel_size_mm']
        o, S, ib = particles.objects(gr, geo); T = geo['bodies']; hb = ib >= 0
        A = np.zeros(len(o)); nb = np.zeros(len(o), int); rho = np.ones(len(o)); phi = np.zeros(len(o))
        if hb.any():
            A[hb] = T[ib[hb], B['Aef']]*px*px; rho[hb] = T[ib[hb], B['rim']]; phi[hb] = T[ib[hb], B['hole']]
            cnt = np.bincount(T[:, B['main']].astype(int), minlength=len(T)+2); nb[hb] = cnt[T[ib[hb], B['id']].astype(int)]
        d = dict(o=o, S=S, ib=ib, T=T, geo=geo, px=px, A=A, nb=nb, rho=rho, phi=phi)
        c = o[:, :2].copy()                                     # the place of an object: its seed, or the centre of the extent of its main body
        if hb.any(): c[hb] = np.c_[0.5*(T[ib[hb], B['ey0']]+T[ib[hb], B['ey1']]), 0.5*(T[ib[hb], B['ex0']]+T[ib[hb], B['ex1']])]
        d['c'] = c; d['rad'] = np.sqrt(A/np.pi)                 # mm: radius of the disc of the same area
        d['P'] = temporal.points(geo, px, c) if len(o) and (geo['d'] > 0).any() else np.zeros((0, 2))
        if target:
            tg = np.load(f'/lab_writer/data/{w}/{im}_target.npz'); mm = tg['mc_mask'] > 0
            yy = np.clip(np.round(o[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(o[:, 1]).astype(int), 0, mm.shape[1]-1)
            d['paint'] = (ndi.binary_dilation(mm, iterations=4)[yy, xx]).astype(int) if mm.any() else -np.ones(len(o), int)
            d['inreg'] = (tg['region_mask'] > 0)[yy, xx]
        out[im] = d
    return out
