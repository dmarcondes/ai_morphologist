"""Contact sheets: rgb and lwir with the target boxes (AP red/orange, AT cyan), for a list of frames. usage: s02_look.py out.png f0001 f0050 ..."""
import numpy as np, sys, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out=sys.argv[1]; fr=sys.argv[2:]
fig,ax=plt.subplots(len(fr),2,figsize=(13,5.2*len(fr)),squeeze=False)
for i,f in enumerate(fr):
    rgb=np.load(f'data/{f}/rgb.npy'); lw=np.load(f'data/{f}/lwir.npy'); t=np.load(f'data/{f}/frame_target.npz',allow_pickle=True); m=json.load(open(f'data/{f}/frame.json'))
    for j,im in enumerate((rgb,lw)):
        ax[i,j].imshow(im); ax[i,j].set_title(f"{f} {m['time_of_day']} {'rgb' if j==0 else 'lwir'}"); ax[i,j].axis('off')
        for b,c in zip(t['boxes'].reshape(-1,4),t['classes']):
            col={'ap_plastic':'red','ap_metal':'orange','at_plastic':'cyan','at_metal':'lime'}[str(c)]
            ax[i,j].add_patch(plt.Rectangle((b[1]-.5,b[0]-.5),b[3]-b[1]+1,b[2]-b[0]+1,fill=False,ec=col,lw=1))
plt.tight_layout(); plt.savefig(out,dpi=70)
