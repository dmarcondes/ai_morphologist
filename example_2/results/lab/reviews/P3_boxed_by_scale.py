"""For each layout site (lab's repaired layout): views (site centre >= half an AT size inside the frame) by frame scale, boxed or not.
Is 'boxed' a sharp function of the body's size in pixels?  Output: per-site table and /tmp/P3/views.pkl"""
import pickle, numpy as np
L=pickle.load(open('/lab/work/r3/layout/layouts.pkl','rb'))
F=L['frames']; S=L['sites']
views=[]
for sid,s in sorted(S.items()):
    zm=complex(*s['map_xy']); rows=[]
    for f,fr in F.items():
        if fr['sess']!=s['sess'] or not fr['registered']: continue
        a,c=fr['G']; z=(zm-c)/a; x,y=z.real,z.imag; sc=float(fr['scale'])
        m=0.5*sc
        if not (m<=x<=639-m and m<=y<=511-m): continue
        boxed=f in s['boxed_frames']
        rows.append((f,sc,boxed,y,x)); views.append((sid,s['label'],s['cls'],s['rel_size'],f,sc,boxed,y,x))
    r=np.array([(v[1],v[2]) for v in rows])
    if len(r)==0: continue
    px=r[:,0]*s['rel_size']
    # best threshold on body size in px: boxed iff px>=t ; report errors
    o=np.argsort(px); pb=r[o,1]; best=min(((pb[:k].sum()+(1-pb[k:]).sum()),k) for k in range(len(pb)+1))
    thr=px[o][best[1]] if best[1]<len(pb) else np.inf
    print('%-13s %-11s rel %.2f views %2d boxed %2d | AT-scale of views: boxed med %5.1f, unboxed med %5.1f | best size cut %5.1f px wrong %d'%(
        s['label'],s['cls'],s['rel_size'],len(r),int(r[:,1].sum()),np.median(r[r[:,1]==1,0]) if r[:,1].any() else np.nan,
        np.median(r[r[:,1]==0,0]) if (r[:,1]==0).any() else np.nan,thr,int(best[0])))
pickle.dump(views,open('/tmp/P3/views.pkl','wb'))
