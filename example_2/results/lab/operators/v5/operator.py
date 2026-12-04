import os, sys, importlib.util, numpy as np
def _load(name):
    spec=importlib.util.spec_from_file_location('mines_'+name,os.path.join(os.path.dirname(os.path.abspath(__file__)),name+'.py'))
    m=importlib.util.module_from_spec(spec); sys.modules['mines_'+name]=m; spec.loader.exec_module(m); return m
core=_load('core')
LOCAL=float(os.environ.get('V5_LOCAL','0')); LINK=float(os.environ.get('V5_LINK','-2')); NC=int(os.environ.get('V5_NC','300')); TAIL=float(os.environ.get('V5_TAIL','0.3')); ROB=os.environ.get('V5_ROB','0')=='1'; CTX=os.environ.get('V5_CTX','1')=='1'
core.OVERLAP[0]=os.environ.get('V5_OVL','0')=='1'
THRESHOLD=0.0     # posterior log-odds: P(mine | evidence) >= 1/2
def run(unit):
    D=os.environ.get('V5_D','3')
    if D=='3': ob,_=core.detect3(unit['images']['rgb'],unit['images']['lwir'],local=LOCAL,link=LINK,robust=ROB,context=CTX,cross=os.environ.get('V5_CROSS','0')=='1',bandpi=os.environ.get('V5_BPI','1')=='1',vmode=os.environ.get('V5_VMODE','A'))
    else: ob,_=core.detect(unit['images']['rgb'],unit['images']['lwir'],local=LOCAL,link=LINK,ncand=NC,tail=TAIL,robust=ROB,context=CTX)
    return {'mines':ob[:,:3].astype(float),'threshold':THRESHOLD}
