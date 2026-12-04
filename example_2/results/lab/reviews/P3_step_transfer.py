"""Does the annotators' cut of a body transfer between sessions?  For bodies identified by eye in noon and afternoon (and morning),
cut = frame AT size above which the body is boxed, fitted on one session (midpoint of the best step), applied to the other."""
import pickle, numpy as np
V=pickle.load(open('/tmp/P3/views.pkl','rb'))
bys={}
for v in V: bys.setdefault(v[0],[]).append((v[5],v[6]))
def cut(vs):
    s=np.array(sorted(vs)); x=s[:,0]; b=s[:,1]
    best=min(((b[:k].sum()+(1-b[k:]).sum()),k) for k in range(len(b)+1)); k=best[1]
    lo=x[k-1] if k>0 else x[0]*0.8; hi=x[k] if k<len(x) else x[-1]*1.25
    return np.sqrt(lo*hi), int(best[0])
def apply(vs,t): return sum((x>=t)!=bool(b) for x,b in vs)
P=[('teal rectangle',112,204,317),('small white ring',121,200,308),('small olive disc',118,203,302),('cold metal AP',116,215,316),
   ('green square',None,201,301),('white dot in dark ring',None,202,300),('white blob',122,220,320)]
tot=[0,0,0,0]
print('body | cut in frame AT px: morning / noon / afternoon | noon cut on afternoon: wrong/views | afternoon cut on noon: wrong/views | unboxed views noon, afternoon')
for name,m,n,a in P:
    cn,_=cut(bys[n]); ca,_=cut(bys[a]); cm=cut(bys[m])[0] if m else float('nan')
    w1=apply(bys[a],cn); w2=apply(bys[n],ca)
    un=sum(1-b for _,b in bys[n]); ua=sum(1-b for _,b in bys[a])
    tot[0]+=w1; tot[1]+=len(bys[a]); tot[2]+=w2; tot[3]+=len(bys[n])
    print('%-24s %5.1f / %5.1f / %5.1f | %2d/%2d | %2d/%2d | %2d, %2d'%(name,cm,cn,ca,w1,len(bys[a]),w2,len(bys[n]),un,ua))
print('total: noon cut on afternoon %d/%d wrong; afternoon cut on noon %d/%d wrong'%tuple(tot))
# baseline: one pooled AP cut from the other session
for src,dst in ((2,3),(3,2)):
    S=[x for s in bys if s//100==src for x in bys[s] if s in [p[src] for p in P]]
    Dv=[x for s in bys if s//100==dst for x in bys[s] if s in [p[dst] for p in P]]
    t,_=cut(S); print('pooled cut of session',src,'= %.1f'%t,'applied to',dst,': wrong %d/%d'%(apply(Dv,t),len(Dv)))
