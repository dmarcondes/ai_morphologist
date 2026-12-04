# Reviewer S (reply 1): random sample of the operator's unpainted particle answers by distance to the breast edge,
# as clean 7 mm crops, to read what they are (calcium, skin line, fold, fibre). Input: T6_answers.csv of paint_pass2.py.
import numpy as np, pandas as pd, json
from PIL import Image, ImageDraw
LAB='/lab'; OUT='/tmp/revS/periph'
d=pd.read_csv('/tmp/revS/stats/T6_answers.csv'); d=d[~d.near_paint]
rng=np.random.default_rng(20261121); rows=[]
for name,lo,hi in [('b2_6',2,6),('b6_15',6,15),('b15',15,1e9)]:
    s=d[(d.dist_edge_mm>=lo)&(d.dist_edge_mm<hi)]; print(name,'unpainted answers',len(s))
    s=s.iloc[rng.permutation(len(s))[:48]].reset_index(drop=True)
    for page in range(2):
        out=Image.new('RGB',(6*320,4*320))
        for k in range(24):
            r=s.iloc[page*24+k]; px=json.load(open(f'{LAB}/data/{r.w}/{r.im}.json')).get('pixel_spacing_mm',0.07) if False else None
            a=np.load(f'{LAB}/data/{r.w}/{r.im}.npy',mmap_mode='r'); H=50; y,x=int(round(r.y)),int(round(r.x))
            t=np.zeros((2*H,2*H)); y0,y1,x0,x1=max(0,y-H),min(a.shape[0],y+H),max(0,x-H),min(a.shape[1],x+H)
            t[y0-(y-H):y1-(y-H),x0-(x-H):x1-(x-H)]=a[y0:y1,x0:x1]
            v=t[t>0] if (t>0).any() else t; l,h=np.percentile(v,[1,99.95]); b=(np.clip((t-l)/(h-l+1e-9),0,1)*255).astype(np.uint8)
            im=Image.fromarray(b).resize((320,320),Image.BICUBIC).convert('RGB'); dr=ImageDraw.Draw(im)
            idx=page*24+k+1; dr.text((4,3),f'{idx} {r.w} {r.im} s={r.score:.1f} e={r.dist_edge_mm:.1f}',fill=(255,255,0))
            dr.line([(150,8+12),(150,8+22)],fill=(255,80,80)); dr.line([(170,20),(170,30)],fill=(255,80,80))  # ticks above centre
            out.paste(im,((k%6)*320,(k//6)*320)); rows.append(dict(band=name,idx=idx,w=r.w,im=r.im,y=r.y,x=r.x,score=r.score,edge=r.dist_edge_mm))
        out.save(f'{OUT}/{name}_p{page+1}.png')
pd.DataFrame(rows).to_csv(f'{OUT}/sample.csv',index=False)
