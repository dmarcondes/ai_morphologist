"""The same bodies in the three sessions (identified by eye on reviews/P3_fig_catalogue_*.png): one row per body,
for each session the view whose frame AT size is nearest 28 px (visible | thermal). Output reviews/P3_fig_same_bodies.png"""
import pickle, numpy as np, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'/lab/reviews')
from P3_crops import tile, T
D='/lab/data'
V=pickle.load(open('/tmp/P3/views.pkl','rb'))
bys={}
for v in V: bys.setdefault(v[0],[]).append(v)
B=[('square plate',109,214,304),('white ringed disc',100,208,311),('white cushion',102,216,313),('disc with a bar',105,209,303),
   ('metal dome',110,217,315),('yellow disc',104,211,307),('blue disc',107,210,306),('pink disc',103,206,310),
   ('teal rectangle (AP)',112,204,317),('small white ring (AP)',121,200,308),('small olive disc (AP)',118,203,302)]
S=Image.new('RGB',(170+3*(2*T+6),len(B)*(T+4)+16),(255,255,255)); d=ImageDraw.Draw(S)
for j,n in enumerate(('morning','noon','afternoon')): d.text((170+j*(2*T+6)+80,2),n,fill=(0,0,0))
for i,(name,*sids) in enumerate(B):
    rels=[bys[s][0][3] for s in sids]
    d.text((2,16+i*(T+4)+30),name+'\nrel. size '+' / '.join('%.2f'%r for r in rels)+'\n'+' / '.join(bys[s][0][1].split(':')[1] for s in sids),fill=(0,0,0))
    for j,s in enumerate(sids):
        tgt=28 if rels[j]>0.7 else 50
        v=min(bys[s],key=lambda v:abs(np.log(v[5]/tgt))+(0 if v[6] else 0.3))
        rgb=np.load(f'{D}/{v[4]}/rgb.npy'); lw=np.load(f'{D}/{v[4]}/lwir.npy'); h=max(8,1.1*v[3]*v[5])
        X=170+j*(2*T+6); Y=16+i*(T+4)
        S.paste(tile(rgb,v[7],v[8],h),(X,Y)); S.paste(tile(lw,v[7],v[8],h),(X+T+1,Y)); d.text((X+2,Y+1),f"{v[4]} AT{v[5]:.0f}",fill=(255,255,0))
S.save('/lab/reviews/P3_fig_same_bodies.png'); print(S.size)
