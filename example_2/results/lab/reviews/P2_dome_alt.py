"""The dome field at the frame's own (target-free) AT scale as an ALTERNATIVE visible signature, no fitted weight:
e_dome(object) = -ln(rank/N) of the best maximum of F1 (AT scale, R_est; helper's /tmp/p2/scale/fr) within 0.6*R_est (min 2 px);
L' = L + (1 - a_V) * max(0, e_dome - v_V)   (the object's visible evidence becomes the larger of ring and dome; a_V = the frame's fit).
Variants: all frames; only frames with meta time_of_day == morning. Counts by PROBLEM.md's rule, with a threshold scan."""
import pickle, numpy as np, sys, json
sys.path.insert(0,'reviews'); from P2_panel import match
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
ses=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
E={}
for f,O in F.items():
    d=np.load(f'/tmp/p2/scale/fr/{f}.npz'); y,x,v=d['est_AT_F1_y'],d['est_AT_F1_x'],d['est_AT_F1_v']; R=float(d['R_est'])
    o=np.argsort(-v); y,x=y[o],x[o]; ev=-np.log((np.arange(len(o))+1)/len(o)); e=np.zeros(len(O['y']))
    for k in range(len(e)):
        j=np.nonzero(np.hypot(y-O['y'][k],x-O['x'][k])<=max(2,0.6*R))[0]
        if len(j): e[k]=ev[j[0]]
    E[f]=e
def count(sc,t=0.0):
    tot=np.zeros((3,5),int)
    for f,O in F.items():
        tg=np.load(f'data/{f}/frame_target.npz',allow_pickle=True); b=tg['boxes']; c=[str(z) for z in tg['classes']]
        s=sc[f]; k=s>=t; tf,pu=match(b,np.column_stack([O['y'][k],O['x'][k],s[k]])); lab=Lb[f][k]
        for j in range(len(b)):
            if tf[j]<0: tot[ses(f),0 if c[j].startswith('ap') else 1]+=1
        fa=pu<0; tot[ses(f),2]+=fa.sum(); tot[ses(f),3]+=(fa&(lab==1)).sum(); tot[ses(f),4]+=(fa&(lab==0)).sum()
    return tot
def show(name,sc):
    c=count(sc); s=c.sum(0); scan=[(count(sc,t).sum(0),t) for t in np.arange(-0.5,3.01,0.25)]
    mn=min(scan,key=lambda z:z[0][:3].sum()); at=lambda fa: min(scan,key=lambda z:abs(z[0][2]-fa))[0]
    print(f'{name:46s} t=0: {s[0]}/{s[1]}/{s[2]} ({s[3]} unboxed, {s[4]} no mine) morn {c[0,:3].tolist()} noon {c[1,:3].tolist()} aft {c[2,:3].tolist()} | min total {mn[0][:3].sum()} at t={mn[1]:.2f} {mn[0][:3].tolist()} | at ~90 no-box: {at(90)[:3].tolist()} ; at ~138: {at(138)[:3].tolist()}')
show('lab L',{f:O['L'] for f,O in F.items()})
boost=lambda f,O: (1-O['par']['a'][0])*np.maximum(0,E[f]-O['U'][:,0])
show('ring or dome, all frames',{f:O['L']+boost(f,O) for f,O in F.items()})
show('ring or dome, frames with meta morning',{f:O['L']+(boost(f,O) if json.load(open(f'data/{f}/frame.json'))['time_of_day']=='morning' else 0) for f,O in F.items()})
for cap in (4,5,6):
    show(f'ring or dome, all frames, only if e_dome>={cap}',{f:O['L']+np.where(E[f]>=cap,boost(f,O),0) for f,O in F.items()})
# the morning metal mine
n=0;k=0
for f,O in F.items():
    if ses(f)!=0: continue
    tg=np.load(f'data/{f}/frame_target.npz',allow_pickle=True)
    for b,c in zip(tg['boxes'],tg['classes']):
        if str(c)!='at_metal': continue
        ins=(O['y']>=b[0]-2)&(O['y']<=b[2]+2)&(O['x']>=b[1]-2)&(O['x']<=b[3]+2)
        if ins.any() and O['L'][ins].max()<0:
            n+=1; k+=(O['L']+boost(f,O))[ins].max()>=0
print('morning at_metal boxes missed by the lab:',n,' reach L\'>=0 with ring-or-dome:',k)
