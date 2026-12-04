"""E1: inside the operator on one frame: candidates near each target, their band, evidences, log-odds; fitted a, pi."""
import sys, numpy as np, importlib.util
L='/lab/'
sp=importlib.util.spec_from_file_location('m_final',L+'operators/final/model.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
for f in sys.argv[1:]:
    rgb=np.load(L+f'data/{f}/rgb.npy'); lw=np.load(L+f'data/{f}/lwir.npy'); t=np.load(L+f'data/{f}/frame_target.npz')
    ob,d=m.detect(rgb,lw,return_all=True); c=d['cand']; U=d['U']; lo=d['lo']
    print(f,'a=',np.round(d['a'],3),'pi=',np.round(d['pi'],4),'ncand',len(c),'per band',np.bincount(d['band'],minlength=4),'top L',np.round(np.sort(lo)[::-1][:5],2))
    for b,cl in zip(t['boxes'],t['classes']):
        y0,x0,y1,x1=b; inb=(c[:,0]>=y0-2)&(c[:,0]<=y1+2)&(c[:,1]>=x0-2)&(c[:,1]<=x1+2)
        if not inb.any(): print('  ',cl,b,'no candidate'); continue
        j=np.where(inb)[0][np.argmax(lo[inb])]
        print('  ',cl,b,'hs %.1f'%(((y1-y0+1)+(x1-x0+1))/4),'best cand r=%.1f band %d U=%s L=%.2f'%(c[j,2],d['band'][j],np.round(U[j],2),lo[j]))
    for b in range(4):
        mm=d['band']==b; uv=np.sort(U[mm,0])[::-1][:3]; print('   band',b,'top u_V',np.round(uv,2))
