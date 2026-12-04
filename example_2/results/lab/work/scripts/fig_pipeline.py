"""Figure for the report: the steps of the operator on two dev frames. reports/fig/pipeline_<frame>.png
panels: visible image with target boxes | thermal display | V (visible rim statistic, max over radii) |
Th (thermal statistic, max over radii) | answers (green: matched to a target, red: not; yellow box: target missed)"""
import sys, importlib.util, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,'work/lib'); import evalmines
spec=importlib.util.spec_from_file_location('final_model','operators/round1/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['final_model']=m; spec.loader.exec_module(m)
def grey(a,lo,hi): return np.repeat((np.clip((a-lo)/(hi-lo),0,1)*255).astype(np.uint8)[...,None],3,2)
for fid in sys.argv[1:]:
    d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy'); t=np.load(d+'frame_target.npz',allow_pickle=True)
    V,Th=m.statistics(rgb,lw); ob=m.detect(rgb,lw); r=evalmines.count(ob[:,:3],0.0,t['boxes'],t['classes'])
    P=[]
    I=Image.fromarray(rgb); dr=ImageDraw.Draw(I)
    for b in t['boxes']: dr.rectangle([b[1]-2,b[0]-2,b[3]+2,b[2]+2],outline=(255,255,255))
    P.append(np.asarray(I)); P.append(lw); P.append(grey(V.max(0),2,25)); P.append(grey(Th.max(0),4,40))
    I=Image.fromarray(rgb); dr=ImageDraw.Draw(I)
    for b,tk in zip(t['boxes'],r['taken']):
        if not tk: dr.rectangle([b[1]-2,b[0]-2,b[3]+2,b[2]+2],outline=(255,255,0),width=2)
    for (y,x,s),a in zip(r['kept'],r['assign']): dr.ellipse([x-5,y-5,x+5,y+5],outline=(0,255,0) if a>=0 else (255,0,0),width=2)
    P.append(np.asarray(I))
    Image.fromarray(np.concatenate([np.concatenate(P[:3],1),np.concatenate([P[3],P[4],np.zeros_like(P[0])],1)],0)).save('reports/fig/pipeline_%s.png'%fid)
    print(fid,r['ap_miss'],r['at_miss'],r['fa'])
