import os, sys, importlib.util, numpy as np
def _load(name):
    spec=importlib.util.spec_from_file_location('mines_'+name,os.path.join(os.path.dirname(os.path.abspath(__file__)),name+'.py'))
    m=importlib.util.module_from_spec(spec); sys.modules['mines_'+name]=m; spec.loader.exec_module(m); return m
core=_load('core')
CUES=tuple(os.environ.get('V4_CUES','A,C,E,M,T,TA').split(','))
THRESHOLD=1.0
def run(unit):
    rgb=unit['images']['rgb']; lw=unit['images']['lwir']
    F=core.cue_fields2(rgb,lw,cues=CUES); LP=core.cue_logp(F); X=sum(LP.values())
    c=core.band_peaks(X)
    return {'mines':np.column_stack([c[:,0],c[:,1],-c[:,4]]).astype(float),'threshold':THRESHOLD}
