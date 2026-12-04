"""Are the three sessions' layouts (lab's repaired layout, built from the boxes) one constellation?
Fit a similarity (with optional reflection) from session A's sites to session B's by RANSAC over pairs, report matched sites and residual in AT sizes."""
import pickle, numpy as np, itertools
L=pickle.load(open('/lab/work/r3/layout/layouts.pkl','rb'))
S={}
for k,s in L['sites'].items():
    S.setdefault(s['sess'],[]).append((k,complex(*s['map_xy']),s['cls'],s['rel_size'],s['n_boxed']))
for k,p in L['probable'].items():
    S['morning'].append((k,complex(*p['map_xy']),'unknown',np.nan,0))
for se in S:
    print(se,len(S[se]))
    for k,z,c,r,n in S[se]: print('  %d (%.2f,%.2f) %s rel=%.2f nbox=%d'%(k,z.real,z.imag,c,r,n))
def fit(A,B,tol=0.35):
    best=(0,None)
    for i,j in itertools.permutations(range(len(A)),2):
        for k,l in itertools.permutations(range(len(B)),2):
            for refl in (0,1):
                a=np.conj(A) if refl else A
                s=(B[k]-B[l])/(a[i]-a[j])
                if not 0.6<abs(s)<1.6: continue
                t=B[k]-s*a[i]
                P=s*a+t
                d=np.abs(P[:,None]-B[None,:])
                m=(d.min(1)<tol).sum()
                if m>best[0]: best=(m,(s,t,refl,d.min(1),d.argmin(1)))
    return best
names=list(S)
for a,b in itertools.combinations(names,2):
    A=np.array([x[1] for x in S[a]]);B=np.array([x[1] for x in S[b]])
    m,(s,t,refl,d,am)=fit(A,B)
    print(f'\n{a}->{b}: matched {m} of {len(A)} (target {len(B)}), scale {abs(s):.3f} rot {np.degrees(np.angle(s)):.1f} refl {refl}')
    for i,x in enumerate(S[a]):
        y=S[b][am[i]]
        print('   %d %-11s -> %d %-11s d=%.2f %s'%(x[0],x[2],y[0],y[2],d[i],'*' if d[i]<0.35 else ''))
