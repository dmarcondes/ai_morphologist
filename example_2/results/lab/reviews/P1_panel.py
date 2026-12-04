"""Panel: rgb | lwir with target boxes (AT=cyan, AP=yellow; missed=red outline thicker) and operator points (green + hit, magenta x false)."""
import numpy as np, json, os, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
L='/lab'
def match(boxes, pts, thr):
    pts=pts[pts[:,2]>=thr] if len(pts) else pts
    order=np.argsort(-pts[:,2]) if len(pts) else []
    found=-np.ones(len(boxes),int); used=np.zeros(len(pts),bool)
    for j in order:
        y,x=pts[j,:2]
        for k,b in enumerate(boxes):
            if found[k]<0 and b[0]-2<=y<=b[2]+2 and b[1]-2<=x<=b[3]+2:
                found[k]=j; used[j]=True; break
    return pts,found,used
def panel(i, out, zoom=None):
    rgb=np.load(f'{L}/data/{i}/rgb.npy'); lw=np.load(f'{L}/data/{i}/lwir.npy')
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); m=json.load(open(f'{L}/data/{i}/frame.json'))
    o=np.load(f'{L}/organiser_runs/round_1/outputs/{i}.npz'); pts,found,used=match(t['boxes'],o['mines'],float(o['threshold']))
    fig,ax=plt.subplots(1,2,figsize=(20,8.2))
    for a,im in zip(ax,(rgb,lw)):
        a.imshow(im); a.axis('off')
        for k,(b,c) in enumerate(zip(t['boxes'],t['classes'])):
            col='cyan' if str(c).startswith('at') else 'yellow'
            ls='-' if found[k]>=0 else '--'
            a.add_patch(plt.Rectangle((b[1]-.5,b[0]-.5),b[3]-b[1]+1,b[2]-b[0]+1,fill=False,ec=col if found[k]>=0 else 'red',lw=1.0,ls=ls))
            a.text(b[1],b[0]-2,str(c).replace('_plastic','P').replace('_metal','M'),color=col,fontsize=6)
        if len(pts):
            a.plot(pts[used,1],pts[used,0],'+',color='lime',ms=5,mew=0.7)
            a.plot(pts[~used,1],pts[~used,0],'x',color='magenta',ms=7,mew=1.2)
        if zoom: a.set_xlim(zoom[1],zoom[3]); a.set_ylim(zoom[2],zoom[0])
    fig.suptitle(f"{i} {m['time_of_day']}  AT miss(red dashed) n={len(t['boxes'])}",fontsize=9)
    plt.tight_layout(pad=0.2); fig.savefig(out,dpi=80); plt.close(fig)
if __name__=='__main__':
    for i in sys.argv[2:]:
        panel(i, f'{sys.argv[1]}/{i}.png')
