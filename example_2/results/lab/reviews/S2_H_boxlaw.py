"""Reviewer S round 2: the boxing law with and without the ghost sites of the layout.
Input /tmp/S2/A/cases.tsv (reviews/S2_A_cases.py). Output printed (-> /tmp/S2/H/boxlaw.txt)."""
import csv, numpy as np, collections
from scipy.optimize import minimize
rows=list(csv.DictReader(open('/tmp/S2/A/cases.tsv'),delimiter='\t'))
GHOST={'morning:13','morning:14','morning:15','morning:17','morning:19','morning:20','morning:23','noon:19'}
for r in rows:
    r['g']=r['site'] in GHOST; r['b']=int(r['boxed']); r['es']=float(r['exp_size']); r['ap']=r['cls'].startswith('ap')
print('cases',len(rows),'unboxed',sum(1-r['b'] for r in rows),'| at ghost sites: cases',sum(r['g'] for r in rows),'unboxed',sum((1-r['b'])*r['g'] for r in rows))
R=[r for r in rows if not r['g']]
print('without ghosts: cases',len(R),'boxed',sum(r['b'] for r in R),'unboxed',sum(1-r['b'] for r in R))
# sites in view per frame
for nm,S in (('all sites',rows),('no ghosts',R)):
    c=collections.Counter(r['frame'] for r in S); v=np.array(list(c.values()))
    for s in ('morning','noon','afternoon'):
        vs=np.array([n for f,n in c.items() if [r for r in S if r['frame']==f][0]['session']==s])
        print(f'  sites in view (>=0.5 AT inside) per registered frame, {nm}, {s}: mean {vs.mean():.1f} sd {vs.std():.1f} n {len(vs)}')
    print(f'  {nm}: all sessions mean {v.mean():.1f} sd {v.std():.1f}')
bins=[(0,6),(6,9),(9,12),(12,16),(16,999)]
print('\nP(box | real site in view) by session, AP/AT, expected box size (px)')
for s in ('morning','noon','afternoon'):
    for ap in (False,True):
        line=[]
        for lo,hi in bins:
            S=[r for r in R if r['session']==s and r['ap']==ap and lo<=r['es']<hi]
            line.append('%d/%d'%(sum(r['b'] for r in S),len(S)) if S else '-')
        print(f'  {s:9s} {"AP" if ap else "AT"}  '+'  '.join(f'{lo}-{hi}: {l}' for (lo,hi),l in zip(bins,line)))
# logistic law: box ~ log(es) (+ AP), leave one session out, with and without ghosts
def fit(X,y):
    f=lambda w: np.sum(np.logaddexp(0,X@w)-y*(X@w))+1e-3*w@w
    return minimize(f,np.zeros(X.shape[1])).x
def ll(p,y): p=np.clip(p,1e-4,1-1e-4); return np.mean(y*np.log(p)+(1-y)*np.log(1-p))
for nm,S in (('all sites (as the lab)',rows),('ghost sites removed',R)):
    print('\n',nm)
    for feats in ('size','size+AP','size*AP'):
        out=[]
        for held in ('morning','noon','afternoon'):
            tr=[r for r in S if r['session']!=held]; te=[r for r in S if r['session']==held]
            def X(L):
                c=[np.ones(len(L)),np.log([r['es'] for r in L])]
                if feats!='size': c.append(np.array([r['ap'] for r in L],float))
                if feats=='size*AP': c.append(c[1]*c[2])
                return np.array(c).T
            w=fit(X(tr),np.array([r['b'] for r in tr],float)); yt=np.array([r['b'] for r in te],float)
            p=1/(1+np.exp(-X(te)@w)); c0=np.mean([r['b'] for r in tr])
            out.append(f'{held}: model {ll(p,yt):.3f} const {ll(np.full(len(yt),c0),yt):.3f} own {ll(np.full(len(yt),yt.mean()),yt):.3f}')
        print(f'  {feats:8s} held-out log-lik per case | '+' | '.join(out))
# AT only
A=[r for r in R if not r['ap']]
for s in ('morning','noon','afternoon'):
    S=[r for r in A if r['session']==s]; print(f'AT real sites {s}: boxed {sum(r["b"] for r in S)}/{len(S)}')
