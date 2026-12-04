"""C11: the law P(box | mine in view), fitted on two sessions and tested on the third (dev frames, session layouts).
Model: logit P = b0 + b1 * ln(expected box size in px) [+ b2 * AP indicator]; maximum likelihood (Newton).
Test: log-likelihood per case and calibration of the predicted probability on the held-out session, against the
constant-rate model of the training sessions. Output: work/r2/tables/visibility_law.txt"""
import numpy as np, csv
R=list(csv.DictReader(open('work/r2/layout/visibility.tsv'),delimiter='\t'))
cols=list(R[0].keys())
sess=np.array([r['sess'] for r in R]); boxed=np.array([float(r['boxed']) for r in R])
size=np.array([float(r['exp_size']) for r in R]); ap=np.array([1.0 if r['cls'].startswith('ap') else 0.0 for r in R])
def fit(X,y,it=50):
    b=np.zeros(X.shape[1])
    for _ in range(it):
        p=1/(1+np.exp(-X@b)); W=p*(1-p)+1e-9; b=b+np.linalg.solve(X.T@(X*W[:,None])+1e-6*np.eye(X.shape[1]),X.T@(y-p))
    return b
def ll(p,y): p=np.clip(p,1e-6,1-1e-6); return float((y*np.log(p)+(1-y)*np.log(1-p)).mean())
out=['cases (site in view, >= half an AT size inside): %d; boxed %.2f; by session: '%(len(R),boxed.mean())+', '.join('%s n=%d boxed %.2f'%(s,(sess==s).sum(),boxed[sess==s].mean()) for s in sorted(set(sess)))]
for name,Xf in [('size only',lambda: np.column_stack([np.ones(len(R)),np.log(size)])),('size + class',lambda: np.column_stack([np.ones(len(R)),np.log(size),ap]))]:
    X=Xf(); out.append('model: '+name)
    for held in sorted(set(sess)):
        tr=sess!=held; te=sess==held; b=fit(X[tr],boxed[tr]); p=1/(1+np.exp(-X[te]@b)); p0=np.full(te.sum(),boxed[tr].mean())
        cal=' '.join('[%.1f-%.1f): n=%d pred %.2f obs %.2f'%(lo,hi,((p>=lo)&(p<hi)).sum(),p[(p>=lo)&(p<hi)].mean(),boxed[te][(p>=lo)&(p<hi)].mean()) for lo,hi in [(0,0.3),(0.3,0.6),(0.6,0.85),(0.85,1.01)] if ((p>=lo)&(p<hi)).sum()>5)
        out.append('  held out %-9s coef %s | log-lik per case: model %.3f, constant rate %.3f, own-session rate %.3f | %s'%(held,np.round(b,2).tolist(),ll(p,boxed[te]),ll(p0,boxed[te]),ll(np.full(te.sum(),boxed[te].mean()),boxed[te]),cal))
open('work/r2/tables/visibility_law.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
