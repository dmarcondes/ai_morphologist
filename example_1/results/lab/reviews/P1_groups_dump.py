"""Run the lab's single-image analysis (operators/final/operator.analyse) on one image and dump every particle with its
raw evidence S (before the member promotion), octave, contrasts, and the single-view groups with their member indices.
Usage: python reviews/P1_groups_dump.py w11 CC_recent  -> /tmp/rp/dump/w11_CC_recent.pkl"""
import sys, os, json, pickle, numpy as np
sys.path.insert(0,'operators/final'); sys.dont_write_bytecode=True
os.environ.setdefault('NUMBA_NUM_THREADS','1')
import operator as _op  # noqa (stdlib) - avoid clash
import importlib.util
spec=importlib.util.spec_from_file_location('lab_operator','operators/final/operator.py'); L=importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
from detect import C, COLS
w,im=sys.argv[1:3]
a=np.load(f'data/{w}/{im}.npy'); px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
r=L.analyse(a,px)
os.makedirs('/tmp/rp/dump',exist_ok=True)
pickle.dump(dict(o=r['o'],S=r['S'],alive=r['alive'],regions=r['regions'],cols=COLS,px=px,geo=dict(off=r['geo']['off'],q=r['geo']['q'],d=r['geo']['d'])),open(f'/tmp/rp/dump/{w}_{im}.pkl','wb'))
print(w,im,len(r['o']),'grains',int(r['alive'].sum()),'particles',len(r['regions']),'groups')
