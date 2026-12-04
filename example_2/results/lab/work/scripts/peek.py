import sys, numpy as np, json
sys.path.insert(0,'work/lib'); import v1core
core=v1core.load('operators/v2/core.py','v2core')
def frame(fid,cues=core.ALL_CUES):
    d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy')
    F=core.cue_fields2(rgb,lw,cues=cues); X=core.summed_evidence(F,cues); p=core.peaks(X)
    t=np.load(d+'frame_target.npz',allow_pickle=True); B=t['boxes']; C=[str(c) for c in t['classes']]
    return F,X,p,B,C
if __name__=='__main__':
    for fid in sys.argv[1:]:
        F,X,p,B,C=frame(fid)
        inb=np.zeros(len(p),int)-1
        for i,b in enumerate(B):
            m=(p[:,0]>=b[0]-2)&(p[:,0]<=b[2]+2)&(p[:,1]>=b[1]-2)&(p[:,1]<=b[3]+2); inb[m&(inb<0)]=i
        bg=np.sort(p[inb<0,2])[::-1]
        s='%s npk=%d bg ranks 1,3,10,30,150: %s | mines: '%(fid,len(p),np.round(bg[[0,2,9,29,min(149,len(bg)-1)]],0).astype(int).tolist())
        for i,b in enumerate(B):
            v=p[inb==i,2]; rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2
            s+='%s%.0f:%s '%(C[i][:2]+C[i][3],rb,'%.0f(r%.0f)'%(v.max(),p[inb==i,3][np.argmax(v)]) if len(v) else '--')
        print(s)
