"""Views of the physical mines that carry most of the operator's misses: for each (session, site) a row of 9 views (rgb | lwir), spread over
its frames, red box = missed, cyan = found. Uses /tmp/revP/map/maps.pkl."""
import pickle, numpy as np, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
M=pickle.load(open('/tmp/revP/map/maps.pkl','rb'))
SITES=[('morning',10),('noon',15),('morning',6),('noon',1),('morning',12),('noon',4),('morning',9),('noon',3)]
NV=9; OUT='/tmp/revP/site_sheets.png'
if len(sys.argv)>1 and sys.argv[1]=='next':   # the next 14 mines by number of misses
    SITES=[('morning',11),('afternoon',0),('afternoon',14),('noon',2),('noon',17),('afternoon',8),('afternoon',20),('morning',18),('noon',0),('afternoon',1),('afternoon',2),('afternoon',3),('noon',9),('afternoon',9)]
    NV=7; OUT='/tmp/revP/site_sheets2.png'
fig,ax=plt.subplots(len(SITES),2*NV,figsize=(2*NV*1.35,len(SITES)*1.5),squeeze=False)
for a in ax.ravel(): a.axis('off')
for r,(tod,site) in enumerate(SITES):
    views=[]
    for i in sorted(M[tod]['assign']):
        a=M[tod]['assign'][i]; ks=np.where(a==site)[0]
        if len(ks)==0: continue
        t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); o=np.load(f'{L}/organiser_runs/round_1/outputs/{i}.npz')
        pts,found,used=match(t['boxes'],o['mines'],float(o['threshold'])); views.append((i,t['boxes'][ks[0]],found[ks[0]]>=0,str(t['classes'][ks[0]])))
    nm=sum(not v[2] for v in views); sel=[views[int(j)] for j in np.linspace(0,len(views)-1,NV)]
    for q,(i,b,f,c) in enumerate(sel):
        rgb=np.load(f'{L}/data/{i}/rgb.npy'); lw=np.load(f'{L}/data/{i}/lwir.npy'); cy=(b[0]+b[2])//2; cx=(b[1]+b[3])//2
        h=int(max(14,1.3*max(b[2]-b[0],b[3]-b[1]))); y0=min(max(cy-h,0),512-2*h); x0=min(max(cx-h,0),640-2*h)
        for s,im in enumerate((rgb,lw)):
            a=ax[r][2*q+s]; a.imshow(im[y0:y0+2*h,x0:x0+2*h],interpolation='nearest')
            a.add_patch(plt.Rectangle((b[1]-x0-.5,b[0]-y0-.5),b[3]-b[1]+1,b[2]-b[0]+1,fill=False,ec='cyan' if f else 'red',lw=0.7))
            if s==0: a.set_title((f'{tod} site {site}: missed {nm}/{len(views)}  ' if q==0 else '')+f'{i} {int(np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1)))}px',fontsize=6,pad=1,loc='left')
plt.tight_layout(pad=0.15); fig.savefig(OUT,dpi=105); plt.close(fig)
