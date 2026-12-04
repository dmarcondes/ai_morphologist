# final_eval.py : evaluation of the outputs of the final operator (work/final_out/<w>.pkl, written by final_run.py).
# Prints: the four error counts at the operator's own threshold (regions read back from the label images), the list of errors,
# regions on prior images, time and memory per woman, agreement with the cached pipeline (work/scripts/tv8.py, time13.py),
# and the calcification statistics (strokes of paint found, answers outside paint).
import sys, json, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0,'work/lab')
from evalreg import evaluate, targets
IM=['CC_recent','MLO_recent','CC_prior','MLO_prior']; WOMEN=[f'w{i:02d}' for i in range(1,39)]
R={w:pickle.load(open(f'work/final_out/{w}.pkl','rb')) for w in WOMEN}
ans={(w,im):[r for r in R[w][im]['regs'] if r[2]>=R[w][im]['region_threshold']] for w in WOMEN for im in IM}
e=evaluate({k:v for k,v in ans.items() if 'recent' in k[1]},WOMEN)
print('targets',e['n_targets'],'| regions missed',e['regions_missed'],'| false regions',e['regions_false'],
      '| women missed',len(e['women_missed']),e['women_missed'],'| false women',len(e['women_false']),e['women_false'])
print('details:',' '.join(f'{w}:{im[:3]}:{k}{n}' for w,im,k,n in e['details']))
print('regions on prior images:',sum(len(v) for k,v in ans.items() if 'prior' in k[1]),'on',sum(1 for k,v in ans.items() if 'prior' in k[1] and v),'of 76 images;',
      'women with a region on a prior:',len({k[0] for k,v in ans.items() if 'prior' in k[1] and v}))
t=np.array([R[w]['time'] for w in WOMEN]); m=np.array([R[w]['maxrss_gb'] for w in WOMEN])
print('time per woman (s): median %.0f max %.0f | peak memory (GB): median %.2f max %.2f'%(np.median(t),t.max(),np.median(m),m.max()))
# agreement with the cached pipeline (work/scripts/tv8.py reproduces stability + pairing on the cached grains and groups)
sys.path.insert(0,'work/scripts'); sys.argv=sys.argv[:1]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import time13                      # stability by score + constellation rule + pairing on the cache
G=time13.answers(1.0,time13.temporal.Z_INC); dmax=0; nd=0
for k,g in G.items():
    v=ans[k]
    if len(g)!=len(v): nd+=1; continue
    for a,b in zip(sorted(v,key=lambda r:(r[0],r[1])),sorted(g,key=lambda r:(r[0],r[1]))): dmax=max(dmax,abs(a[0]-b[0]),abs(a[1]-b[1]))
print('agreement with the cached pipeline (time13.answers) on the 76 recent images: images with a different number of regions',nd,'| largest centroid difference (px) %.2f'%dmax)
# calcifications
CLEAN=[w for w in WOMEN if all(np.load(f'data/{w}/{im}_target.npz')['mc_mask'].sum()==0 for im in IM)]
print('women without any paint:',CLEAN)
for thr in (None,5.0):
    ns=0; nf=0; nin=0; nout=0; cl=[]; allc=[]
    for w in WOMEN:
        for im in IM:
            o=R[w][im]; mc=o['mc']; th=o['mc_threshold'] if thr is None else thr; mc=mc[mc[:,2]>=th]
            tg=np.load(f'data/{w}/{im}_target.npz'); sl,n=ndi.label(tg['mc_mask']>0,structure=np.ones((3,3)))
            if n:
                d,idx=ndi.distance_transform_edt(sl==0,return_indices=True); near=np.where(d<=4,sl[idx[0],idx[1]],0)
                st=near[np.clip(np.round(mc[:,0]).astype(int),0,sl.shape[0]-1),np.clip(np.round(mc[:,1]).astype(int),0,sl.shape[1]-1)]
                ns+=n; nf+=len(set(st[st>0])); nin+=int((st>0).sum()); nout+=int((st==0).sum())
            else: nout+=len(mc)
            allc.append(len(mc))
            if w in CLEAN: cl.append(len(mc))
    print('mc threshold',('%.2f'%R['w01']['CC_recent']['mc_threshold']) if thr is None else thr,'| strokes of paint',ns,'found',nf,'(%.3f)'%(nf/ns),
          '| answers in paint',nin,'outside',nout,'| answers per image: median %.0f mean %.1f'%(np.median(allc),np.mean(allc)),
          '| in women without paint: mean %.1f max %d'%(np.mean(cl),max(cl)) if cl else '')
