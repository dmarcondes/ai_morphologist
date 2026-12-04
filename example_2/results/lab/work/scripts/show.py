import numpy as np, sys, json
from PIL import Image, ImageDraw
COL={'ap_plastic':(0,255,255),'ap_metal':(0,255,0),'at_plastic':(255,255,255),'at_metal':(80,160,255)}
def panel(fid, boxes=True, scale=1):
    d='data/%s/'%fid
    rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy')
    t=np.load(d+'frame_target.npz',allow_pickle=True)
    ims=[]
    for im in (rgb,lw):
        I=Image.fromarray(im)
        if scale!=1: I=I.resize((640*scale,512*scale),Image.NEAREST)
        if boxes:
            dr=ImageDraw.Draw(I)
            for b,c in zip(t['boxes'],t['classes']):
                y0,x0,y1,x1=[int(v)*scale for v in b]
                dr.rectangle([x0-2,y0-2,x1+2,y1+2],outline=COL[str(c)])
        ims.append(np.asarray(I))
    return np.concatenate(ims,1)
if __name__=='__main__':
    fids=sys.argv[2:]; out=sys.argv[1]
    P=[panel(f) for f in fids]
    Image.fromarray(np.concatenate(P,0)).save(out)
