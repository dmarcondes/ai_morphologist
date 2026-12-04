# fgr.py w im cy cx half [smin=-3] : grains of the final detector in a window, with score, alive flag and absorption cause
import sys, pickle, numpy as np
sys.path.insert(0,'operators/final')
from detect import C
w,im=sys.argv[1:3]; cy,cx,half=map(int,sys.argv[3:6]); smin=float(sys.argv[6]) if len(sys.argv)>6 else -3
z=np.load(f'work/gr7/{w}_{im}.npz'); o=z['o']; S,al=pickle.load(open('work/gr7_SA_KsigD.pkl','rb'))[(w,im)]
m=(abs(o[:,0]-cy)<half)&(abs(o[:,1]-cx)<half)&(S>=smin)
print('  id     y     x oct    W   dyn   T8  T15  T30     S alive  bext leak  hosts(h1..h3: id,S)')
for i in np.nonzero(m)[0][np.argsort(-S[m])]:
    r=o[i]; hs=[int(r[C[h]]) for h in ('h1','h2','h3')]
    print(f'{i:5d} {r[0]:5.0f} {r[1]:5.0f} {r[2]:3.0f} {r[3]:5.1f} {r[4]:5.1f} {r[5]:4.1f} {r[6]:4.1f} {r[7]:4.1f} {S[i]:5.1f} {int(al[i]):3d}  {r[C["bext"]]:5.1f} {r[C["leak"]]:3.0f} ',
          ' '.join(f'{h}:{S[h]:.1f}:lk{o[h,C["leak"]]:.0f}' if h>=0 else '-' for h in hs), 'unres' if r[4]<r[3]/2 else '')
