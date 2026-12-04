"""Reviewer S round 2: morning, AT mines: thermal contrast against the share of shadow at the mine's place.
Input: reviews/S2_A_cases.tsv (shadow_share = share of the disc 2r in the shadow phase, Otsu on blue chromaticity;
zth = signed disc-minus-annulus thermal contrast in units of the frame's clutter)."""
import csv, numpy as np, collections
from scipy.stats import spearmanr
R=list(csv.DictReader(open('/lab/reviews/S2_A_cases.tsv'),delimiter='\t'))
sites=['morning:%d'%i for i in range(0,12)]
m=[r for r in R if r['site'] in sites]
sh=np.array([float(r['shadow_share']) for r in m]); z=np.array([float(r['zth']) for r in m])
print('views',len(m),'spearman(shadow share, zth) = %.2f p = %.1e'%spearmanr(sh,z))
d=collections.defaultdict(list)
for r in m: d[r['site']].append((float(r['shadow_share']),float(r['zth'])))
a=np.array([np.median(np.array(d[s]),0) for s in sites])
for s,(x,y) in zip(sites,a): print(' ',s,'shadow share %.2f  zth %.1f'%(x,y))
print('across the 12 mines: spearman = %.2f p = %.2f'%spearmanr(a[:,0],a[:,1]))
