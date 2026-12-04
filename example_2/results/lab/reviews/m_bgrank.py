"""Reviewer M: for every target, how many BACKGROUND peaks (outside every box +2 px) of the same statistic and band are at least
as strong as the target's strongest own peak; minimum over the bands. bgrank = 0 means: no background ring of the frame, in that band,
is as strong as this mine's. Output /tmp/revM/bgrank.tsv ; summary printed.  usage: python3 reviews/m_bgrank.py [nproc]"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, json, glob, csv, importlib.util, numpy as np, multiprocessing
sys.dont_write_bytecode=True
def load():
    spec=importlib.util.spec_from_file_location('fm_bg','operators/final/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['fm_bg']=m; spec.loader.exec_module(m); return m
_m=None
def work(fid):
    global _m
    if _m is None: _m=load()
    m=_m; P=m.PARAMS; d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy'); t=np.load(d+'frame_target.npz',allow_pickle=True); B=t['boxes']
    V,Th=m.statistics(rgb,lw,P); out=np.full((len(B),2,4,3),np.nan)   # [box, stat, band, (bgrank, own value rank overall, margin over the strongest background peak in units of the band's fitted beta)]
    for s,Z in enumerate([V,Th]):
        L=m.BandLaw(Z,P)
        for b in range(4):
            pk=L.pk[b]; val=L.M[b][pk[:,0].astype(int),pk[:,1].astype(int)]
            inb=np.zeros((len(B),len(pk)),bool)
            for i,bx in enumerate(B): inb[i]=(pk[:,0]>=bx[0]-2)&(pk[:,0]<=bx[2]+2)&(pk[:,1]>=bx[1]-2)&(pk[:,1]<=bx[3]+2)
            bg=~inb.any(0)
            for i in range(len(B)):
                if inb[i].any():
                    z=val[inb[i]].max(); out[i,s,b,0]=(val[bg]>=z).sum(); out[i,s,b,1]=(val>=z).sum(); out[i,s,b,2]=(z-val[bg].max())/(L.law[b][1][1] if L.law[b][1] else np.nan)
    return fid,out
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with multiprocessing.get_context('fork').Pool(int(sys.argv[1]) if len(sys.argv)>1 else 3) as p: res=dict(p.map(work,fids,chunksize=2))
    np.savez('/tmp/revM/bgrank_full.npz',**res)
    T=list(csv.DictReader(open('work/tables/targets_final3.tsv'),delimiter='\t')); k={}
    rows=[]
    for r in T:
        f=r['frame']; i=k.get(f,0); k[f]=i+1; o=res[f][i]
        bv=np.nanmin(o[0,:,0]) if np.isfinite(o[0,:,0]).any() else 999; bt=np.nanmin(o[1,:,0]) if np.isfinite(o[1,:,0]).any() else 999
        rows.append((f,r['time'],r['class'],float(r['radius_px']),int(r['border']),int(r['found']),bv,bt,float(r['log_odds'])))
    with open('/tmp/revM/bgrank.tsv','w') as fo:
        fo.write('frame\ttime\tclass\thalf\tborder\tfound\tbgrank_V\tbgrank_Th\tlog_odds\n')
        for r in rows: fo.write('\t'.join(str(x) for x in r)+'\n')
    R=np.array([r[3:] for r in rows],float); tm=np.array([r[1] for r in rows]); cl=np.array([r[2] for r in rows])
    half,border,found,bv,bt,lo=R.T
    def line(nm,s):
        if s.sum()==0: return
        x=np.minimum(bv[s],bt[s])
        print('%-34s n=%4d | bgrank_V: =0 %.2f  <=2 %.2f  <=9 %.2f  median %g | bgrank_Th: =0 %.2f <=2 %.2f | best of the two =0: %.2f, <=2: %.2f'%(nm,s.sum(),(bv[s]==0).mean(),(bv[s]<=2).mean(),(bv[s]<=9).mean(),np.median(bv[s]),(bt[s]==0).mean(),(bt[s]<=2).mean(),(x==0).mean(),(x<=2).mean()))
    line('found targets',found==1); line('missed targets',found==0)
    for t_ in ['morning','noon','afternoon']:
        for c in ['at_plastic','at_metal','ap_plastic','ap_metal']: line('missed %s %s'%(t_,c),(found==0)&(tm==t_)&(cl==c))
    for a,b in [(0,4),(4,6),(6,8),(8,11),(11,99)]: line('missed half-size %d-%d'%(a,b),(found==0)&(half>=a)&(half<b))
    line('missed, not at border',(found==0)&(border==0))
