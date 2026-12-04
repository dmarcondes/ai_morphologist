"""labels of cached objects for hyper-parameter estimation and accounting (dev only; uses boxes and session layouts).
label: 2 = best object of a box (target); 3 = other object in a box; 1 = on a physical mine site without a box in the
frame; 0 = not a mine (off the layout, registered frame); -1 = unknown (frame not registered)."""
import sys, pickle, numpy as np
sys.path.insert(0,'work/r2/layout'); import layout_tools as lt
def label_objects(objs, strength=None):
    lab={}
    for f,O in objs.items():
        l=np.zeros(len(O['y']),int); box=O['box']; s=strength[f] if strength is not None else O['X'].max(1)
        for i in np.unique(box[box>=0]):
            j=np.nonzero(box==i)[0]; l[j]=3; l[j[np.argmax(s[j])]]=2
        out=box<0
        if not lt.registered(f): l[out]=-1
        elif out.any():
            cl=lt.classify_points(f,np.column_stack([O['y'][out],O['x'][out]])); idx=np.nonzero(out)[0]
            l[idx[(cl['site']>=0)&~cl['boxed']]]=1; l[idx[(cl['site']>=0)&cl['boxed']]]=3
        lab[f]=l
    return lab
