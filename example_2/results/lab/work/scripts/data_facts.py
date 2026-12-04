"""Facts about the dev data quoted in the report (section 1). Output: work/tables/data_facts.txt"""
import numpy as np, glob, json
out=[]; n=[]; sAT=[]; ratio={'at':[], 'ap':[]}; nn=[]; border=0; tot=0; gfloor={}
for d in sorted(glob.glob('data/f*')):
    t=np.load(d+'/frame_target.npz',allow_pickle=True); b=t['boxes'].astype(float); c=np.array([str(x) for x in t['classes']])
    tod=json.load(open(d+'/frame.json'))['time_of_day']; n.append(len(b)); tot+=len(b)
    border+=int(((b[:,0]<=1)|(b[:,1]<=1)|(b[:,2]>=510)|(b[:,3]>=638)).sum())
    s=np.sqrt((b[:,2]-b[:,0]+1)*(b[:,3]-b[:,1]+1)); inner=(b[:,0]>2)&(b[:,1]>2)&(b[:,2]<509)&(b[:,3]<637); at=np.char.startswith(c,'at')
    if (at&inner).sum()>=2:
        m=np.median(s[at&inner]); sAT.append(m)
        ratio['at']+=list(s[at&inner]/m); ratio['ap']+=list(s[~at&inner]/m)
        if len(b)>=6:
            cy=(b[:,0]+b[:,2])/2; cx=(b[:,1]+b[:,3])/2; D=np.hypot(cy[:,None]-cy[None],cx[:,None]-cx[None])/m; np.fill_diagonal(D,np.inf); nn+=list(D.min(1))
    lw=np.load(d+'/lwir.npy'); gfloor.setdefault(tod,[]).append(np.percentile(lw[...,1],1))
out.append('frames %d, boxes %d, per frame mean %.1f median %d min %d max %d'%(len(n),tot,np.mean(n),np.median(n),min(n),max(n)))
out.append('boxes touching the frame border: %d'%border)
sAT=np.array(sAT); out.append('median AT box size (sqrt(h*w), px) per frame: min %.1f max %.1f; quartiles %s'%(sAT.min(),sAT.max(),np.round(np.percentile(sAT,[25,50,75]),1).tolist()))
out.append('AT box size / frame median AT size: percentiles 2,10,50,90,98 = %s'%np.round(np.percentile(ratio['at'],[2,10,50,90,98]),2).tolist())
out.append('AP box size / frame median AT size: percentiles 2,10,50,90,98 = %s'%np.round(np.percentile(ratio['ap'],[2,10,50,90,98]),2).tolist())
out.append('nearest-neighbour distance between box centres, in frame median AT sizes (frames with >= 6 boxes): percentiles 1,10,50,90 = %s'%np.round(np.percentile(nn,[1,10,50,90]),2).tolist())
for k,v in gfloor.items(): out.append('thermal display, 1st percentile of the green channel, %s: median %.0f (min %.0f, max %.0f)'%(k,np.median(v),min(v),max(v)))
open('work/tables/data_facts.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
