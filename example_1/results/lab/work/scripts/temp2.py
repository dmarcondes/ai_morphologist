# temp2.py emin smin tol : recent macro bodies (non-leak, ext>=emin mm, S>=smin) and their best prior counterpart within tol mm (nipple-relative)
import sys, json, numpy as np
sys.path.insert(0,'work/lab')
from tab4 import *; from geom import nipple
emin=float(sys.argv[1]); smin=float(sys.argv[2]); tol=float(sys.argv[3])
t=np.load('work/gr6_all.npy'); G=np.load('work/gr6_SA_G.npy'); S=G[:,0]; al=G[:,1]>0
def rel(w,im,yx):
    px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; z=np.load(f'work/mask16/{w}_{im}.npz'); nip,side=nipple(z['d']>0,float(z['q']))
    return np.column_stack([yx[:,0]*px-nip[0],(yx[:,1]*px-nip[1])*side]),px
res=[]
for wi in range(1,39):
    w=f'w{wi:02d}'
    for v in ('CC','MLO'):
        mr=np.nonzero((t[:,X['wi']]==wi)&(t[:,X['ii']]==IM.index(v+'_recent')))[0]; mp=np.nonzero((t[:,X['wi']]==wi)&(t[:,X['ii']]==IM.index(v+'_prior')))[0]
        pr,pxr=rel(w,v+'_recent',t[mr,:2]); pp,pxp=rel(w,v+'_prior',t[mp,:2])
        big=al[mr]&(t[mr,X['leak']]==0)&(t[mr,X['bext']]*pxr>=emin)&(S[mr]>=smin)&(t[mr,X['dskin']]>=6)
        cand=al[mp]&(t[mp,X['bext']]*pxp>=emin/2)&(S[mp]>=0)
        for i in np.nonzero(big)[0]:
            d=np.hypot(*(pp[cand]-pr[i]).T)
            e=t[mp[cand],X['bext']]*pxp; er=t[mr[i],X['bext']]*pxr
            ok=(d<=tol)&(e>=er/2)&(e<=er*2)
            res.append((wi,v=='MLO',t[mr[i],X['region']]>0,er,S[mr[i]],ok.any(),d[ok].min() if ok.any() else -1,t[mr[i],0],t[mr[i],1]))
res=np.array(res,float)
for nm,m in [('in-region',res[:,2]==1),('outside',res[:,2]==0)]:
    x=res[m]; print(nm,'n',len(x),'with prior counterpart',int(x[:,5].sum()),f'({x[:,5].mean():.2f})')
for r in res[res[:,2]==1]: print('  in-region w%02d %s ext %.1f S %.1f prior %d d %.1f  (y %d x %d)'%(r[0],'MLO' if r[1] else 'CC',r[3],r[4],r[5],r[6],r[7],r[8]))
np.save('work/temp2.npy',res)
