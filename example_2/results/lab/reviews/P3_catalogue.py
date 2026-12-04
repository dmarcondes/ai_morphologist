"""The bodies of each session (lab's repaired layout): for every site its 3 largest views, visible | thermal, window = 1.1 x the body's size.
Rows sorted by class then relative size. Output reviews/P3_fig_catalogue_<session>.png"""
import pickle, numpy as np, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'/lab/reviews')
from P3_crops import tile, T
D='/lab/data'
V=pickle.load(open('/tmp/P3/views.pkl','rb'))
bys={}
for v in V: bys.setdefault(v[0],[]).append(v)
for sess,base in (('morning',100),('noon',200),('afternoon',300)):
    sids=[s for s in bys if base<=s<base+100]
    def key(s):
        v=bys[s][0]; rel=v[3] if v[3]==v[3] else 0.3
        return (0 if rel>0.7 else 1, -rel)
    sids.sort(key=key)
    cols=3; S=Image.new('RGB',(cols*(2*T+4)+150,len(sids)*(T+4)),(255,255,255)); d=ImageDraw.Draw(S)
    for i,s in enumerate(sids):
        vs=sorted(bys[s],key=lambda v:-v[5])
        # 3 views: largest, median-large, smallest boxed
        bx=[v for v in vs if v[6]]
        pick=[vs[0], vs[len(vs)//3], (bx[-1] if bx else vs[-1])]
        v0=vs[0]; rel=v0[3] if v0[3]==v0[3] else 0.35
        d.text((2,i*(T+4)+4),f"{v0[1]}\n{v0[2]}\nrel {rel:.2f}\nviews {len(vs)} boxed {len(bx)}\nsmallest boxed:\n AT {bx[-1][5]:.0f}px" if bx else f"{v0[1]}\n{v0[2]}\nviews {len(vs)} boxed 0",fill=(0,0,0))
        for j,v in enumerate(pick):
            rgb=np.load(f'{D}/{v[4]}/rgb.npy'); lw=np.load(f'{D}/{v[4]}/lwir.npy'); h=max(8,1.1*rel*v[5])
            X=150+j*(2*T+4); Y=i*(T+4)
            S.paste(tile(rgb,v[7],v[8],h),(X,Y)); S.paste(tile(lw,v[7],v[8],h),(X+T+1,Y))
            d.text((X+2,Y+1),f"{v[4]} AT{v[5]:.0f}{'' if v[6] else ' NOBOX'}",fill=(255,255,0))
    S.save(f'/lab/reviews/P3_fig_catalogue_{sess}.png'); print(sess,S.size)
