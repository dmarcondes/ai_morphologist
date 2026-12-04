import sys, time, numpy as np
sys.path.insert(0,'work/lib'); sys.path.insert(0,'work/scripts'); import v1core, regions, show
core=v1core.load('operators/v2/core.py','v2core')
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
for fid in sys.argv[1:]:
    rgb=np.load('data/%s/rgb.npy'%fid); t0=time.time()
    Y=core.whiten(rgb); tr=0
    for c in range(3):
        gy=ndi.gaussian_filter(Y[...,c],1.0,order=(1,0)); gx=ndi.gaussian_filter(Y[...,c],1.0,order=(0,1)); tr=tr+gx*gx+gy*gy
    w=-np.log(1-core.rank01(tr)+1e-6)
    Ys=ndi.gaussian_filter(Y,(0.7,0.7,0))
    ch=[Ys@d for d in regions.DIRS]
    R=regions.extract(ch,w); s=regions.score(R); k=regions.nms(R,s,40)
    t=np.load('data/%s/frame_target.npz'%fid,allow_pickle=True); B=t['boxes']
    print(fid,'regions',len(R),'time %.1f'%(time.time()-t0))
    hit=[]
    for i in k:
        y,x=R[i,0],R[i,1]; h=((y>=B[:,0]-2)&(y<=B[:,2]+2)&(x>=B[:,1]-2)&(x<=B[:,3]+2)).any(); hit.append(h)
    print('  top scores (T=in a box):',' '.join('%.0f%s'%(s[i],'T' if h else 'f') for i,h in zip(k,hit)))
    S=2; P=show.panel(fid,scale=S)[:, :640*S]; I=Image.fromarray(P); d=ImageDraw.Draw(I)
    for n_,i in enumerate(k[:30]):
        r=np.sqrt(R[i,2]/np.pi); y,x=R[i,0],R[i,1]
        d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],outline=(255,0,0)); d.text(((x+r)*S+2,(y-r)*S),'%d:%.0f'%(n_+1,s[i]),fill=(255,255,0))
    I.save('work/fig/reg_%s.png'%fid)
