"""Evaluation as in PROBLEM.md. A target is found if an answer point lies inside its box or within 2 px.
One-to-one, answer points served in decreasing score."""
import numpy as np
def match(mines, boxes, tol=2.0):
    """mines (n,3) [y,x,score] (already thresholded). returns (assign: for each mine idx of box or -1)"""
    mines=np.asarray(mines,float).reshape(-1,3); boxes=np.asarray(boxes,float).reshape(-1,4)
    assign=-np.ones(len(mines),int); taken=np.zeros(len(boxes),bool)
    for i in np.argsort(-mines[:,2],kind='stable'):
        y,x=mines[i,:2]
        if len(boxes)==0: break
        ok=(y>=boxes[:,0]-tol)&(y<=boxes[:,2]+tol)&(x>=boxes[:,1]-tol)&(x<=boxes[:,3]+tol)&~taken
        if ok.any():
            c=np.where(ok)[0]
            cy=(boxes[c,0]+boxes[c,2])/2; cx=(boxes[c,1]+boxes[c,3])/2
            j=c[np.argmin((cy-y)**2+(cx-x)**2)]
            assign[i]=j; taken[j]=True
    return assign, taken
def count(mines, thr, boxes, classes):
    mines=np.asarray(mines,float).reshape(-1,3)
    m=mines[mines[:,2]>=thr]
    a,taken=match(m,boxes)
    cl=np.array([str(c) for c in classes])
    ap=np.array([c.startswith('ap') for c in cl],bool)
    return dict(ap_miss=int((~taken&ap).sum()), at_miss=int((~taken&~ap).sum()), fa=int((a<0).sum()),
                n_ap=int(ap.sum()), n_at=int((~ap).sum()), taken=taken, assign=a, kept=m)
