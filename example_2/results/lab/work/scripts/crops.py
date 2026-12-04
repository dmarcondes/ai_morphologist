import numpy as np, glob, sys
from PIL import Image
# contact sheet of mine crops: rgb over lwir, context = 2x box, resized to 64x64
def sheet(sel, out, n=120, seed=0, S=72):
    rng=np.random.default_rng(seed)
    items=[]
    for d in sorted(glob.glob('data/f*')):
        t=np.load(d+'/frame_target.npz',allow_pickle=True)
        for b,c in zip(t['boxes'],t['classes']):
            sz=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))
            if sel(str(c),sz): items.append((d,b,sz))
    idx=rng.choice(len(items),min(n,len(items)),replace=False)
    items=[items[i] for i in idx]; items.sort(key=lambda t:-t[2])
    tiles=[]
    for d,b,sz in items:
        rgb=np.load(d+'/rgb.npy'); lw=np.load(d+'/lwir.npy')
        cy=(b[0]+b[2])//2; cx=(b[1]+b[3])//2; r=int(max(b[2]-b[0],b[3]-b[1])*0.5*2)+2
        pads=[]
        for im in (rgb,lw):
            p=np.pad(im,((r,r),(r,r),(0,0)))
            cr=p[cy:cy+2*r+1,cx:cx+2*r+1]
            pads.append(np.asarray(Image.fromarray(cr).resize((S,S),Image.BICUBIC if 2*r+1>S else Image.NEAREST)))
        tiles.append(np.concatenate(pads,0))
    ncol=15
    while len(tiles)%ncol: tiles.append(np.zeros_like(tiles[0]))
    rows=[np.concatenate(tiles[i:i+ncol],1) for i in range(0,len(tiles),ncol)]
    Image.fromarray(np.concatenate(rows,0)).save(out)
    print(out,len(items))
if __name__=='__main__':
    for cls in ['at_plastic','at_metal','ap_plastic','ap_metal']:
        sheet(lambda c,s:c==cls, 'work/fig/crops_%s.png'%cls, n=90)
