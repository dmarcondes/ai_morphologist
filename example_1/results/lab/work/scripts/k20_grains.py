# k20_grains.py tag w [key=value ...] : as r2_grains.py, but with the frozen sweep copy work/r2/sweep/op/detect.py (copy of
# operators/final with G1, MASK_WIN made settable) -> work/r2/gr_<tag>/<w>.pkl (dict image -> (o, geo)); key=value sets module
# constants of detect (e.g. H0=2.0) for the front-end sensitivity sweep of K20 (tags s_*).
import sys, os, json, pickle, time, numpy as np
sys.path.insert(0, 'work/r2/sweep/op')
import detect
tag, w = sys.argv[1], sys.argv[2]
for kv in sys.argv[3:]:
    k, v = kv.split('='); setattr(detect, k, eval(v))
os.makedirs(f'work/r2/gr_{tag}', exist_ok=True)
res = {}; t0 = time.time()
for im in ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']:
    a = np.load(f'data/{w}/{im}.npy'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    res[im] = detect.grains(a, px=px)
pickle.dump(res, open(f'work/r2/gr_{tag}/{w}.pkl', 'wb'))
print(tag, w, 'grains', {im: len(res[im][0]) for im in res}, '%.0f s' % (time.time()-t0), flush=True)
