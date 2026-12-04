# Reviewer M, round 1. cache_grains.py wNN ... : grain tables of the delivered operator (copy in /tmp/reviewM/op), per image
# -> /tmp/reviewM/cache/<w>_<image>.pkl = dict(o=grain table, geo=geo, px=pixel size, shape=image shape)
import sys, json, pickle, numpy as np
sys.path.insert(0, '/tmp/reviewM/op')
from detect import grains
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
for w in sys.argv[1:]:
    for im in IM:
        a = np.load(f'/lab/data/{w}/{im}.npy'); meta = json.load(open(f'/lab/data/{w}/{im}.json'))
        px = float(meta['pixel_size_mm']); o, geo = grains(a, px=px)
        pickle.dump(dict(o=o, geo=geo, px=px, shape=a.shape, meta=meta), open(f'/tmp/reviewM/cache/{w}_{im}.pkl', 'wb'))
    print(w, flush=True)
