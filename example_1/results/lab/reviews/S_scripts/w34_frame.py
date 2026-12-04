# Reviewer S (reply 1): positions of three bodies of w34 in the lab's nipple frame (nipples from reviews/S_results/nipples.txt), mm.
import numpy as np
P=0.07
nip={('CC','rec'):(156.7,85.5),('CC','pri'):(157.1,77.8),('MLO','rec'):(189.4,78.0),('MLO','pri'):(177.1,71.4)}
obj={'target cluster / prior single body':{('CC','rec'):(1765,1645),('CC','pri'):(1676,1699),('MLO','rec'):(2178,1455),('MLO','pri'):(1804,1418)},
     'rim calcification':{('CC','rec'):(2069,1566),('CC','pri'):(1712,1472),('MLO','rec'):(2918,1594),('MLO','pri'):(2595,1508)},
     'solid coarse body':{('CC','rec'):(2531,1878),('CC','pri'):(2272,1691),('MLO','rec'):(3265,1941),('MLO','pri'):(2995,1788)}}
rel={o:{k:np.array(v)*P-np.array(nip[k]) for k,v in d.items()} for o,d in obj.items()}
for o,d in rel.items():
    print(o)
    for k,v in d.items(): print(f'   {k[0]:3s} {k[1]}  rel nipple ({v[0]:6.1f},{v[1]:6.1f}) mm   distance {np.hypot(*v):5.1f} mm')
for v in ['CC','MLO']:
    s=np.array([rel[o][(v,'rec')]-rel[o][(v,'pri')] for o in obj]); r=s-s.mean(0)
    print(v,'shift recent-prior in the frame, mm:',[f'{np.hypot(*x):.1f}' for x in s],' residual after the common shift:',[f'{np.hypot(*x):.1f}' for x in r])
