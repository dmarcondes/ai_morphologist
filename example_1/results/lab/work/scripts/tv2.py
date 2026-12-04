# tv2.py : which coordinate is conserved between CC and MLO? target region centroids: nipple distance, depth from the nipple (x),
# depth from the chest border of the image
import sys, json, numpy as np
sys.path.insert(0,'work/lab')
from geom import nipple
from scipy import ndimage as ndi
rows=[]
for wi in range(1,39):
    w=f'w{wi:02d}'; T={}
    for v in ('CC','MLO'):
        im=v+'_recent'; rm=np.load(f'data/{w}/{im}_target.npz')['region_mask']; lab,n=ndi.label(rm)
        px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; z=np.load(f'work/mask16/{w}_{im}.npz'); nip,side=nipple(z['d']>0,float(z['q']))
        W=rm.shape[1]*px
        T[v]=[(np.hypot(c[0]*px-nip[0],c[1]*px-nip[1]), abs(c[1]*px-nip[1]), (c[1]*px if side>0 else W-c[1]*px), c[0]*px-nip[0]) for c in ndi.center_of_mass(rm,lab,range(1,n+1))]
    if len(T['CC'])==1 and len(T['MLO'])==1:
        a,b=T['CC'][0],T['MLO'][0]; rows.append([wi,a[0]-b[0],a[1]-b[1],a[2]-b[2]])
        print(w,'dist %6.1f %6.1f | depth-from-nipple %6.1f %6.1f | chest-dist %6.1f %6.1f | dy(CC) %6.1f dy(MLO) %6.1f'%(a[0],b[0],a[1],b[1],a[2],b[2],a[3],b[3]))
r=np.array(rows)
for j,nm in [(1,'nipple distance'),(2,'depth from nipple'),(3,'distance from chest border')]:
    d=np.abs(r[:,j]); print(nm,'|delta| median %.1f  rms %.1f  max %.1f  n>10mm %d of %d'%(np.median(d),np.sqrt((d**2).mean()),d.max(),(d>10).sum(),len(d)))
