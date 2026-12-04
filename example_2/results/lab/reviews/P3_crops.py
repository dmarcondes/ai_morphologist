"""Crop sheets of the round-3 organiser run: misses, answers on no box, and found boxes (sample).
Each tile: visible | thermal, window = max(20, 1.6*box size) px half-width, upscaled to 120 px; label frame/class/size/score."""
import numpy as np, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'/lab/reviews')
from P3_view import load, match
D='/lab/data'
T=120
def tile(a,cy,cx,h,box=None,pt=None):
    H,W=a.shape[:2]; y0,x0=int(round(cy-h)),int(round(cx-h)); n=2*int(round(h))+1
    out=np.zeros((n,n,3),np.uint8)+40
    ys=slice(max(0,y0),min(H,y0+n)); xs=slice(max(0,x0),min(W,x0+n))
    out[ys.start-y0:ys.stop-y0, xs.start-x0:xs.stop-x0]=a[ys,xs]
    im=Image.fromarray(out).resize((T,T),Image.NEAREST if n<40 else Image.BICUBIC); d=ImageDraw.Draw(im); s=T/n
    if box is not None:
        d.rectangle([(box[1]-x0)*s-1,(box[0]-y0)*s-1,(box[3]+1-x0)*s+1,(box[2]+1-y0)*s+1],outline=(0,255,255))
    if pt is not None:
        px,py=(pt[1]-x0+.5)*s,(pt[0]-y0+.5)*s; d.line([px-5,py,px+5,py],fill=(255,0,255)); d.line([px,py-5,px,py+5],fill=(255,0,255))
    return im
items={'miss':[],'fa':[],'found':[]}
for f in sorted(os.listdir(D)):
    rgb,lw,boxes,cls,m,meta=load(f); found,used=match(boxes,m)
    szAT=[max(b[2]-b[0],b[3]-b[1])+1 for b,c in zip(boxes,cls) if c.startswith('at')]
    sAT=np.median(szAT) if szAT else np.nan
    for i,b in enumerate(boxes):
        sz=max(b[2]-b[0],b[3]-b[1])+1
        it=(f,meta['time_of_day'][:2],cls[i],sz,(b[0]+b[2])/2,(b[1]+b[3])/2,b,None,sAT, m[found[i],2] if found[i]>=0 else np.nan)
        items['miss' if found[i]<0 else 'found'].append(it)
    for j,p in enumerate(m):
        if used[j]<0: items['fa'].append((f,meta['time_of_day'][:2],'FA',sAT if sAT==sAT else 20,p[0],p[1],None,p,sAT,p[2]))
def sheet(its,name,cols=8,ctx=1.6):
    rows=(len(its)+cols-1)//cols
    S=Image.new('RGB',(cols*(2*T+6),rows*(T+14)),(255,255,255)); d=ImageDraw.Draw(S)
    for k,(f,tod,c,sz,cy,cx,b,p,sAT,sc) in enumerate(its):
        rgb=np.load(f'{D}/{f}/rgb.npy'); lw=np.load(f'{D}/{f}/lwir.npy')
        h=max(16,ctx*sz); X=(k%cols)*(2*T+6); Y=(k//cols)*(T+14)
        S.paste(tile(rgb,cy,cx,h,b,p),(X,Y+12)); S.paste(tile(lw,cy,cx,h,b,p),(X+T+1,Y+12))
        d.text((X+1,Y),f'{f} {tod} {c[:2]}{c[3] if len(c)>3 else ""} s{sz:.0f} AT{sAT:.0f} L{sc:.1f}',fill=(0,0,0))
    S.save(name); print(name,len(its),S.size)
if __name__=='__main__':
    out='/tmp/P3/crops'; os.makedirs(out,exist_ok=True)
    mi=items['miss']
    for tag,sel in (('miss_at',[x for x in mi if x[2].startswith('at')]),('miss_ap',[x for x in mi if x[2].startswith('ap')])):
        for k in range(0,len(sel),48): sheet(sel[k:k+48],f'{out}/{tag}_{k//48}.png')
    fa=items['fa']
    for k in range(0,len(fa),48): sheet(fa[k:k+48],f'{out}/fa_{k//48}.png')
    rng=np.random.default_rng(0); fo=items['found']
    for tag,pre in (('found_at','at'),('found_ap','ap')):
        sel=[x for x in fo if x[2].startswith(pre)]; idx=sorted(rng.choice(len(sel),48,replace=False)); sheet([sel[i] for i in idx],f'{out}/{tag}.png')
    import pickle; pickle.dump(items,open('/tmp/P3/items.pkl','wb'))
    print({k:len(v) for k,v in items.items()})
