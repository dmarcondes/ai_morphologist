import sys, numpy as np
sys.path.insert(0,'work/lib'); import v1core
core=v1core.load(sys.argv[2] if len(sys.argv)>2 else 'operators/v5/core.py','v5core')
fid=sys.argv[1]; d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy')
ob,info=core.detect(rgb,lw); c=info['cand']; U=info['U']; lo=info['lo']
t=np.load(d+'frame_target.npz',allow_pickle=True); B=t['boxes']; C=[str(x) for x in t['classes']]
print(fid,'n cand',len(c),'a',np.round(info['a'],2),'pi %.3f'%info['pi'],'objects>=0:',(ob[:,2]>=0).sum())
inb=np.zeros(len(c),bool)
for i,b in enumerate(B):
    m=(c[:,0]>=b[0]-2)&(c[:,0]<=b[2]+2)&(c[:,1]>=b[1]-2)&(c[:,1]<=b[3]+2); inb|=m
    rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2
    if m.any():
        j=np.nonzero(m)[0][np.argmax(lo[m])]; print('GT %s rb=%4.1f: r=%4.1f ev=%s U=%s lo=%5.1f'%(C[i][:2]+C[i][3],rb,c[j,2],np.round(c[j,3:],1),np.round(U[j],1),lo[j]))
    else: print('GT %s rb=%4.1f: no candidate'%(C[i][:2]+C[i][3],rb))
o=np.argsort(-np.where(inb,-99,lo))[:6]
for j in o: print('BG (%3d,%3d) r=%4.1f ev=%s U=%s lo=%5.1f'%(c[j,0],c[j,1],c[j,2],np.round(c[j,3:],1),np.round(U[j],1),lo[j]))
