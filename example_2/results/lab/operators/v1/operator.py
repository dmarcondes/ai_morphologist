import os, sys, importlib.util, numpy as np
def _load(name):
    # helper modules are loaded by path: the operator directory is never put on sys.path (operator.py would shadow the stdlib module)
    spec=importlib.util.spec_from_file_location('mines_'+name,os.path.join(os.path.dirname(os.path.abspath(__file__)),name+'.py'))
    m=importlib.util.module_from_spec(spec); sys.modules['mines_'+name]=m; spec.loader.exec_module(m); return m
core=_load('core')
CUES=tuple(os.environ.get('V1_CUES','A,C,T').split(','))
THRESHOLD=1.0   # -log10 NFA
def run(unit):
    rgb=unit['images']['rgb']; lw=unit['images']['lwir']
    F=core.cue_fields(rgb,lw,cues=CUES); E=core.evidence(F,CUES); d=core.detect(E)
    return {'mines':d[:,:3].astype(float),'threshold':THRESHOLD}
