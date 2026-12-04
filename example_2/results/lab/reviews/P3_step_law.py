"""How sharp is 'boxed' as a function of the body's size in pixels? Wrong views of the best step (boxed iff size >= cut) with the cut
(a) one per body (site), (b) one per session and class group AT/AP, (c) one per class group; and with the frame's AT size (flight level) instead."""
import pickle, numpy as np, collections
V=pickle.load(open('/tmp/P3/views.pkl','rb'))
V=[v for v in V if v[3]==v[3]]   # boxed sites only (rel_size known)
def wrong(px,b):
    o=np.argsort(px); pb=np.asarray(b,float)[o]
    return min(pb[:k].sum()+(1-pb[k:]).sum() for k in range(len(pb)+1))
def tot(keyf):
    g=collections.defaultdict(list)
    for v in V: g[keyf(v)].append((v[3]*v[5],v[6]))
    return sum(wrong(np.array([a for a,_ in x]),[b for _,b in x]) for x in g.values()), len(g)
n=len(V); nb=sum(v[6] for v in V)
print('views',n,'boxed',nb,'without a box',n-nb)
grp=lambda v:'AT' if v[3]>0.7 else 'AP'
for name,k in (('one cut per body',lambda v:v[0]),('one cut per session x AT/AP',lambda v:(v[0]//100,grp(v))),('one cut per AT/AP',grp),('one cut for all',lambda v:0)):
    w,m=tot(k); print('%-30s cuts %2d  wrong views %4d (%.1f%% of views; %.0f%% of the %d unboxed explained)'%(name,m,w,100*w/n,100*(1-w/(n-nb)),n-nb))
# by session, per body
for s in (1,2,3):
    vv=[v for v in V if v[0]//100==s and grp(v)=='AP']
    g=collections.defaultdict(list)
    for v in vv: g[v[0]].append((v[3]*v[5],v[6]))
    w=sum(wrong(np.array([a for a,_ in x]),[b for _,b in x]) for x in g.values())
    print('session',s,'AP views',len(vv),'boxed',sum(v[6] for v in vv),'wrong with per-body cut',int(w))
