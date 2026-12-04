"""How many pixels of the unaltered dev frames have a colour channel at 0 or 255 (the pixels RESPONSE_2 R5 (a)
would drop from the colour metric)? Per session: median and max share per frame, and share of boxes containing one."""
import numpy as np, json
L='/lab/data/'
S={'morning':[], 'noon':[], 'afternoon':[]}; B={'morning':[0,0], 'noon':[0,0], 'afternoon':[0,0]}
for i in range(1,218):
    f='f%04d'%i; x=np.load(L+f+'/rgb.npy'); s=json.load(open(L+f+'/frame.json'))['time_of_day']
    m=((x==0)|(x==255)).any(2); S[s].append(m.mean())
    for b in np.load(L+f+'/frame_target.npz',allow_pickle=True)['boxes']:
        B[s][0]+=1; B[s][1]+=bool(m[b[0]:b[2]+1,b[1]:b[3]+1].any())
for s in S:
    v=np.array(S[s]); print('%-9s frames %d: share of pixels with a channel at 0/255: median %.4f%%, max %.3f%%, frames with any %d; boxes containing one %d/%d'%(s,len(v),100*np.median(v),100*v.max(),(v>0).sum(),B[s][1],B[s][0]))
