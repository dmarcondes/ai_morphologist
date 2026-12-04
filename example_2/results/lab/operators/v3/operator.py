import os, sys, importlib.util, numpy as np
def _load(name):
    spec=importlib.util.spec_from_file_location('mines_'+name,os.path.join(os.path.dirname(os.path.abspath(__file__)),name+'.py'))
    m=importlib.util.module_from_spec(spec); sys.modules['mines_'+name]=m; spec.loader.exec_module(m); return m
core=_load('core')
CUES=tuple(os.environ.get('V3_CUES','A,C,E,M,T,TA').split(','))
MODE=os.environ.get('V3_MODE','fisher')
THRESHOLD=1.0
def run(unit):
    rgb=unit['images']['rgb']; lw=unit['images']['lwir']
    F=core.cue_fields2(rgb,lw,cues=CUES); LP=core.cue_logp(F)
    if MODE=='two':
        c,ev,stat=core.combine2(LP,{'V':[k for k in CUES if k in 'ACEM'],'T':[k for k in CUES if k in ('T','TA')]}); score=-core.pot_nfa(stat)
    else:
        c,ev,stat=core.combine(LP,mode=MODE); score=-core.pot_nfa(stat) if MODE=='fisher' else (stat-np.log(len(CUES)))/np.log(10)
    return {'mines':np.column_stack([c[:,0],c[:,1],score]).astype(float),'threshold':THRESHOLD}
