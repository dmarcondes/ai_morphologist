"""Is a texture group just a busy patch?  For the lab's best single-view group at each ROI (from /tmp/rp/dump):
k members with S >= s in a disc of radius r.  Compare k with what the patch's own grain population predicts:
  B   = density of ALL grains of the image (octaves 0-1, any S) in the disc / their density over the breast,
  Bf  = the same for 'fibre grains' (W - T30 >= 4: grains sitting on a structure >= 30 px long of height >= 4),
  E_g = N_s * |disc| / |breast|  (uniform null),  E_c = E_g * Bf (null proportional to the fibre grains of the disc).
-> /tmp/rp/busy.txt"""
import pickle, csv, os, math, numpy as np
out=[]; rows=[]
for r in csv.DictReader(open('/tmp/rp/rois.csv')):
    f=f"/tmp/rp/dump/{r['woman']}_{r['view']}_recent.pkl"
    d=pickle.load(open(f,'rb')); o=np.asarray(d['o']); S=np.asarray(d['S']); al=np.asarray(d['alive']); px=d['px']
    cy,cx=float(r['cy']),float(r['cx'])
    gs=[g for g in d['regions'] if math.hypot(g['cy']-cy,g['cx']-cx)*px<=8]
    if not gs: out.append(f"{r['id']:12s} {r['kind']:6s} no group"); continue
    g=max(gs,key=lambda g:g['score'])
    lo=o[:,2]<=1; fib=lo&((o[:,3]-o[:,7])>=4)
    cell=2.0/px                                                   # breast area from occupied 2 mm cells
    occ=len(set(zip((o[lo,0]//cell).astype(int),(o[lo,1]//cell).astype(int))))*4.0
    dd=np.hypot(o[:,0]-g['cy'],o[:,1]-g['cx'])*px; ind=dd<=g['r']; ad=math.pi*g['r']**2
    B=(ind&lo).sum()/ad/(lo.sum()/occ); Bf=(ind&fib).sum()/ad/(fib.sum()/occ)
    Ns=(al&(S>=g['s'])).sum(); Eg=Ns*ad/occ; Ec=Eg*Bf
    m=np.asarray(g['mem'],int); mm=o[m,:2]*px
    D=np.hypot(mm[:,None,0]-mm[None,:,0],mm[:,None,1]-mm[None,:,1]); np.fill_diagonal(D,1e9); nn=np.median(D.min(1))
    rows.append((r['id'],r['kind'],g['k'],g['r'],g['s'],B,Bf,Eg,Ec,g['k']/max(Ec,1e-9),nn))
    out.append(f"{r['id']:12s} {r['kind']:6s} k={g['k']:2d} r={g['r']:.1f} s={g['s']:+.1f} | B={B:4.2f} Bf={Bf:4.2f} | E_g={Eg:5.2f} E_c={Ec:5.2f} k/E_g={g['k']/Eg:6.1f} k/E_c={g['k']/max(Ec,1e-9):6.1f} | nn_med={nn:.2f} mm")
open('/tmp/rp/busy.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
