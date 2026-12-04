import numpy as np, json
LAB='/lab'
o=np.load(f'{LAB}/organiser_runs/round_1/outputs/w28/CC_recent.npz')
mc=o['mc']; rl=o['region_labels']; print(o['region_scores'])
a=np.load(f'{LAB}/data/w28/CC_recent.npy'); print(a.shape, a.dtype)
# points in the row: x small (chest wall side at left), list all mc with their region label
lab=rl[mc[:,0].astype(int), mc[:,1].astype(int)]
for l in np.unique(lab[lab>0]):
    p=mc[lab==l]; print('region',l,'n',len(p),'y range',p[:,0].min(),p[:,0].max(),'x range',p[:,1].min(),p[:,1].max())
# all mc within 40 px of row y of the false region
ys=mc[lab>0][:,0]
for l in np.unique(lab[lab>0]):
    p=mc[lab==l]
    if p[:,1].max()<600:
        y0=np.median(p[:,0]); q=mc[np.abs(mc[:,0]-y0)<40]; q=q[np.argsort(q[:,1])]
        print(np.round(q,1))
        # row profile: mean over x 0..600 of rows around y0
        yy=int(y0); band=a[yy-25:yy+26, 50:600].astype(float)
        print('row means', np.round(band.mean(1)-band.mean(),1))
