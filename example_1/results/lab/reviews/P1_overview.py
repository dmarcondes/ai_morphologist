import numpy as np, json, os, glob
from scipy import ndimage as ndi
D='data'; O='organiser_runs/round_1/outputs'
rows=[]
for w in sorted(os.listdir(D)):
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        m=json.load(open(f'{D}/{w}/{im}.json'))
        t=np.load(f'{D}/{w}/{im}_target.npz')
        o=np.load(f'{O}/{w}/{im}.npz')
        mc=t['mc']; rm=t['region_mask']
        lab,n=ndi.label(rm)
        ps=m['pixel_size_mm']
        # target regions
        treg=[]
        for k in range(1,n+1):
            ys,xs=np.nonzero(lab==k)
            inreg=0
            if len(mc): inreg=int(sum(lab[int(round(y)),int(round(x))]==k for y,x,a in mc))
            treg.append((round(ys.mean()),round(xs.mean()),round(np.sqrt(len(ys)*ps*ps/np.pi)*2,1),inreg))
        omc=o['mc']; thr=float(o['mc_threshold']); rthr=float(o['region_threshold'])
        nomc=int((omc[:,2]>=thr).sum()) if len(omc) else 0
        rl=o['region_labels']; rs=o['region_scores']
        areg=[]
        for k in range(1,len(rs)+1):
            ys,xs=np.nonzero(rl==k)
            if len(ys)==0: continue
            areg.append((round(ys.mean()),round(xs.mean()),round(np.sqrt(len(ys)*ps*ps/np.pi)*2,1),round(float(rs[k-1]),2),bool(rs[k-1]>=rthr), bool(rm[int(ys.mean()),int(xs.mean())])))
        print(w,im,m['rows'],m['cols'],ps,'paintMC',len(mc),'opMC',nomc,'/',len(omc),'T',treg,'A(thr %.2f)'%rthr,areg)
