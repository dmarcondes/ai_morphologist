# final_modeb.py w : the delivered operator loaded as the organiser might: operators/final first on the path and `import operator` before any
# other import (the file then stands for the standard module `operator`; guard line at its top). One woman, compared with the cached run X1d.
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, 'operators/final')
import operator
import json, pickle, numpy as np
w = sys.argv[1]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
unit = {'id': 'unit', 'images': {im: np.load(f'data/{w}/{im}.npy') for im in IM}, 'meta': {im: json.load(open(f'data/{w}/{im}.json')) for im in IM}}
out = operator.run(unit); ref = pickle.load(open(f'work/r2/out_X1d/{w}.pkl', 'rb'))
for im in IM:
    o = out[im]; lab = np.asarray(o['region_labels']); n = int(lab.max()) if lab.size else 0
    print(w, im, 'mc', len(o['mc']), 'ref', len(ref[im]['mc']), 'same mc:', len(o['mc']) == len(ref[im]['mc']) and np.allclose(np.asarray(o['mc'], float), np.asarray(ref[im]['mc'], float)), '| regions', n, 'ref', len(ref[im]['regs']), 'scores', np.round(np.asarray(o['region_scores'], float), 4), [round(q[2], 4) for q in ref[im]['regs']])
