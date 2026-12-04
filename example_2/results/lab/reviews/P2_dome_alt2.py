"""As P2_dome_alt.py, but the dome evidence is given by the lab's own law of a list of peaks (model.fit_law / apply_law: censored
exponential tail, predictive) applied to the list of maxima of F1 at the frame's AT scale (R_est), instead of a plain rank."""
import pickle, numpy as np, sys, json
sys.path.insert(0,'reviews'); from P2_panel import match; import P2_thermal_common as C
m=C.model(); P=m.PARAMS
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
ses=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
E={}; MX={}
for f,O in F.items():
    d=np.load(f'/tmp/p2/scale/fr/{f}.npz'); y,x,v=d['est_AT_F1_y'],d['est_AT_F1_x'],d['est_AT_F1_v']; R=float(d['R_est'])
    u=m.apply_law(m.fit_law(v,P),v) if len(v)>=5 else np.zeros(len(v)); o=np.argsort(-u); y,x,u=y[o],x[o],u[o]; e=np.zeros(len(O['y']))
    for k in range(len(e)):
        j=np.nonzero(np.hypot(y-O['y'][k],x-O['x'][k])<=max(2,0.6*R))[0]
        if len(j): e[k]=u[j[0]]
    E[f]=e; MX[f]=(y,x,u,R)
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
    print(f'{name:40s} t=0: {s[0]}/{s[1]}/{s[2]} ({s[3]} unboxed, {s[4]} no mine) morn {c[0,:3].tolist()} noon {c[1,:3].tolist()} aft {c[2,:3].tolist()} | min total {mn[0][:3].sum()} at t={mn[1]:.2f} {mn[0][:3].tolist()} | at ~90 no-box: {at(90)[:3].tolist()} ; at ~138: {at(138)[:3].tolist()}')
show('lab L',{f:O['L'] for f,O in F.items()})
boost=lambda f,O: (1-O['par']['a'][0])*np.maximum(0,E[f]-O['U'][:,0])
show('ring or dome (list law), all frames',{f:O['L']+boost(f,O) for f,O in F.items()})
show('ring or dome (list law), meta morning',{f:O['L']+(boost(f,O) if ses(f)==0 else 0) for f,O in F.items()})
# evidence of the dome at boxes, by group
g={'morning at_metal missed':[], 'morning at_metal found':[], 'morning at_plastic':[], 'noon AT':[], 'afternoon AT':[]}; bg=[]
for f,O in F.items():
    tg=np.load(f'data/{f}/frame_target.npz',allow_pickle=True); y,x,u,R=MX[f]; inany=np.zeros(len(u),bool)
    for b,c in zip(tg['boxes'],tg['classes']):
        c=str(c); j=(y>=b[0]-2)&(y<=b[2]+2)&(x>=b[1]-2)&(x<=b[3]+2); inany|=j
        if not c.startswith('at'): continue
        ub=u[j].max() if j.any() else 0.0
        ins=(O['y']>=b[0]-2)&(O['y']<=b[2]+2)&(O['x']>=b[1]-2)&(O['x']<=b[3]+2); found=ins.any() and O['L'][ins].max()>=0
        key=('morning at_metal '+('found' if found else 'missed')) if (ses(f)==0 and c=='at_metal') else 'morning at_plastic' if ses(f)==0 else 'noon AT' if ses(f)==1 else 'afternoon AT'
        g[key].append(ub)
    if Lb[f].min()>=0: bg.append(np.sort(u[~inany])[::-1][:3])   # three strongest maxima outside every box (registered frames)
for k,v in g.items(): v=np.array(v); print(f'{k:26s} n={len(v):4d} dome evidence (nats) quantiles 10/25/50/75/90: {np.percentile(v,[10,25,50,75,90]).round(1)}  share >=8: {(v>=8).mean():.2f}  >=10: {(v>=10).mean():.2f}')
bg=np.array([b for b in bg if len(b)==3]); print('strongest / 2nd / 3rd maximum outside every box, per registered frame: medians',np.median(bg,0).round(1),' share of frames whose strongest outside-box maximum >=8:',(bg[:,0]>=8).mean().round(2),' >=10:',(bg[:,0]>=10).mean().round(2))
