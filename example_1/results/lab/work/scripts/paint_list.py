import numpy as np, sys
for w in sys.argv[1:]:
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        t=np.load(f'data/{w}/{im}_target.npz'); mc=t['mc']
        print(w,im,' '.join(f'({int(r[0])},{int(r[1])},{int(r[2])})' for r in mc))
