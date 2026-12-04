# zonearea.py : area of the zone (breast minus the 6 mm peripheral band) per image, from the cached grids -> stdout (work/zonearea.txt)
import numpy as np
A = []
for i in range(1, 39):
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        z = np.load(f'work/gr7/w{i:02d}_{im}.npz'); q = float(z['q']); A.append((z['d'] >= 6).sum()*q*q)
A = np.array(A); print('zone area (mm2): min %.0f quartiles %.0f %.0f %.0f max %.0f' % (A.min(), *np.percentile(A, [25, 50, 75]), A.max()))
print('pi 15^2 / median zone area = %.3f' % (np.pi*225/np.median(A)))
