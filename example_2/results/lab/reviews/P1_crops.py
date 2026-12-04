"""Contact sheets of targets: for each, rgb crop | lwir crop (window = max(48, 3*box)), upsampled nearest. Usage: P1_crops.py out.png mode [filter]"""
import numpy as np, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def collect():
    rows=[]
    for i in sorted(os.listdir(f'{L}/data')):
        t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); m=json.load(open(f'{L}/data/{i}/frame.json'))
        o=np.load(f'{L}/organiser_runs/round_1/outputs/{i}.npz'); pts,found,used=match(t['boxes'],o['mines'],float(o['threshold']))
        b=t['boxes']; at=np.array([str(c).startswith('at') for c in t['classes']])
        sz=np.sqrt((b[:,2]-b[:,0]+1)*(b[:,3]-b[:,1]+1)) if len(b) else np.array([])
        atsz=np.median(sz[at]) if at.any() else np.nan
        for k in range(len(b)):
            rows.append(dict(f=i,tod=m['time_of_day'],box=b[k],cls=str(t['classes'][k]),found=found[k]>=0,sz=sz[k],atsz=atsz,
                             border=b[k,0]<=1 or b[k,1]<=1 or b[k,2]>=510 or b[k,3]>=638))
        for j in np.where(~used)[0]:
            rows.append(dict(f=i,tod=m['time_of_day'],box=np.array([pts[j,0]-8,pts[j,1]-8,pts[j,0]+8,pts[j,1]+8]).astype(int),cls='FA',found=False,sz=16,atsz=atsz,border=False,score=pts[j,2]))
    return rows
def sheet(rows,out,ncol=8,win=None):
    n=len(rows); nr=(n+ncol-1)//ncol
    fig,ax=plt.subplots(nr,ncol*2,figsize=(ncol*2*1.5,nr*1.65),squeeze=False)
    for a in ax.ravel(): a.axis('off')
    cache={}
    for q,r in enumerate(rows):
        if r['f'] not in cache: cache[r['f']]=(np.load(f"{L}/data/{r['f']}/rgb.npy"),np.load(f"{L}/data/{r['f']}/lwir.npy"))
        rgb,lw=cache[r['f']]; b=r['box']; cy=(b[0]+b[2])//2; cx=(b[1]+b[3])//2
        h=win or int(max(20,1.6*max(b[2]-b[0],b[3]-b[1])))
        y0=min(max(cy-h,0),512-2*h); x0=min(max(cx-h,0),640-2*h)
        for s,im in enumerate((rgb,lw)):
            a=ax[q//ncol][2*(q%ncol)+s]; a.imshow(im[y0:y0+2*h,x0:x0+2*h],interpolation='nearest')
            a.add_patch(plt.Rectangle((b[1]-x0-.5,b[0]-y0-.5),b[3]-b[1]+1,b[2]-b[0]+1,fill=False,ec='cyan' if r['found'] else 'red',lw=0.6))
            if s==0: a.set_title(f"{r['f']} {r['cls'].replace('_plastic','P').replace('_metal','M')} {r['sz']:.0f}/{r['atsz']:.0f}",fontsize=6,pad=1)
    plt.tight_layout(pad=0.1); fig.savefig(out,dpi=110); plt.close(fig)
if __name__=='__main__':
    rows=collect(); mode=sys.argv[2]; out=sys.argv[1]
    sel=[r for r in rows if eval(mode,{},dict(r=r,**r))]
    step=int(sys.argv[3]) if len(sys.argv)>3 else 1
    sel=sel[::step][:int(sys.argv[4]) if len(sys.argv)>4 else 64]
    print(len(sel)); sheet(sel,out)
