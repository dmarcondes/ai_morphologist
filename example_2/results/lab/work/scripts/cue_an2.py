import pickle, numpy as np, json, glob, sys
sys.path.insert(0,'work/lib'); import feat
res=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'work/cue_table2.pkl','rb'))
R=feat.RADII
rows=[]
for fid,cu in sorted(res.items()):
    t=np.load('data/%s/frame_target.npz'%fid,allow_pickle=True); B=t['boxes'].astype(float); C=[str(c) for c in t['classes']]
    tod=json.load(open('data/%s/frame.json'%fid))['time_of_day'][:4]
    rb=np.sqrt((B[:,2]-B[:,0]+1)*(B[:,3]-B[:,1]+1))/2 if len(B) else np.zeros(0)
    at=np.array([c.startswith('at') for c in C]); rAT=np.median(rb[at]) if at.any() else np.nan
    for k,c in cu.items():
        y,x,s,z=c.T; r=R[s.astype(int)]
        inany=np.zeros(len(c),bool)
        for b in B: inany|=(y>=b[0]-2)&(y<=b[2]+2)&(x>=b[1]-2)&(x<=b[3]+2)
        for i,b in enumerate(B):
            ins=(y>=b[0]-2)&(y<=b[2]+2)&(x>=b[1]-2)&(x<=b[3]+2)&(r>=0.5*rb[i])&(r<=1.3*rb[i])
            best=z[ins].max() if ins.any() else 0.0
            bs=r[ins][np.argmax(z[ins])] if ins.any() else 0
            nb_any=int(((z>best)&~inany).sum())
            nb_adm=int(((z>best)&~inany&(r>=0.2*rAT)&(r<=1.3*rAT)).sum()) if np.isfinite(rAT) else nb_any
            nb_same=int(((z>best)&~inany&(r>=0.6*rb[i])&(r<=1.5*rb[i])).sum())
            rows.append((fid,tod,C[i],rb[i],best,nb_any,nb_adm,nb_same,bs,k))
pickle.dump(rows,open('work/cue_an2_rows.pkl','wb'))
CU=sorted(set(r[9] for r in rows))
def summ(sel,label):
    out=[]
    for k in CU:
        v=[r for r in rows if r[9]==k and sel(r)]
        a=np.array([r[5] for r in v]); b=np.array([r[6] for r in v]); c=np.array([r[7] for r in v])
        out.append('%s n=%d any0=%.2f adm0=%.2f adm3=%.2f same0=%.2f same3=%.2f'%(k,len(v),(a==0).mean(),(b==0).mean(),(b<=3).mean(),(c==0).mean(),(c<=3).mean()))
    print(label+' :: '+' | '.join(out))
for T in ['morn','noon','afte']:
    for cls in ['at','ap']: summ(lambda r:r[1]==T and r[2].startswith(cls),'%s %s'%(T,cls))
for lo,hi in [(0,4),(4,7),(7,11),(11,16),(16,40)]: summ(lambda r:lo<=r[3]<hi,'half-size %d-%d'%(lo,hi))
M={k:np.array([r[6] for r in rows if r[9]==k]) for k in CU}
A=np.array(list(M.values())); print('adm: any cue 0: %.3f; any cue<=3: %.3f'%((A.min(0)==0).mean(),(A.min(0)<=3).mean()))
for a in CU:
    for b in CU:
        if a<b: print('  %s|%s adm0 %.3f'%(a,b,(np.minimum(M[a],M[b])==0).mean()))
