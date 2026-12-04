"""Paint as an oracle of time: for each ROI of the recent image (target regions and the lab's false regions), the painted
strokes (>= 0.2 mm) within it, and how many of them have a painted stroke of the prior image at the same place after the
best common translation (search +-20 mm around the nipple-frame position of the ROI in the prior, from /tmp/rp/h1/reg.csv
columns coarse_cy, coarse_cx; a recent stroke is matched if a prior stroke lies within 1 mm after translation).
Chance matches: one stroke always can be matched if the prior has any stroke in the window, so read 'matched' against n.
-> /tmp/rp/paint_time.txt"""
import pickle, csv, numpy as np, json
S=pickle.load(open('/tmp/rp/strokes.pkl','rb'))
P={}
for w,im,y,x,d,inreg,do,ps in S:
    if d>=0.2: P.setdefault((w,im),[]).append((y,x,d))
out=[]
for r in csv.DictReader(open('/tmp/rp/h1/reg.csv')):
    w,v=r['woman'],r['view']; px=json.load(open(f'data/{w}/{v}_recent.json'))['pixel_size_mm']; ppx=json.load(open(f'data/{w}/{v}_prior.json'))['pixel_size_mm']
    cy,cx=float(r['cy']),float(r['cx']); qy,qx=float(r['coarse_cy']),float(r['coarse_cx'])
    R=np.array(P.get((w,v+'_recent'),[])).reshape(-1,3); Q=np.array(P.get((w,v+'_prior'),[])).reshape(-1,3)
    if r['kind']=='target':
        m=np.load(f'data/{w}/{v}_recent_target.npz')['region_mask']; sel=np.array([m[int(y),int(x)] and np.hypot(y-cy,x-cx)*px<16 for y,x,_ in R],bool) if len(R) else np.zeros(0,bool)
    else: sel=np.hypot(R[:,0]-cy,R[:,1]-cx)*px<=6 if len(R) else np.zeros(0,bool)
    A=(R[sel,:2]-[cy,cx])*px if len(R) else np.zeros((0,2)); n=len(A)
    B=(Q[:,:2]-[qy,qx])*ppx if len(Q) else np.zeros((0,2)); B=B[np.hypot(B[:,0],B[:,1])<=30] if len(B) else B
    best=(0,None)
    if n and len(B):
        for a in A:
            for b in B:
                t=b-a
                if np.hypot(*t)>20: continue
                D=np.hypot(A[:,None,0]+t[0]-B[None,:,0],A[:,None,1]+t[1]-B[None,:,1]); k=int((D.min(1)<=1.0).sum())
                if k>best[0]: best=(k,t)
    t=best[1]
    # prior strokes inside the translated ROI disc (radius = max dist of A from centre + 2 mm)
    rad=(np.hypot(A[:,0],A[:,1]).max()+2) if n else 6
    npri=int((np.hypot(B[:,0]-t[0],B[:,1]-t[1])<=rad).sum()) if t is not None else 0
    out.append(f"{r['id']:12s} {r['kind']:6s} painted recent n={n:2d} | matched in prior {best[0]:2d} | prior strokes in the translated disc {npri:2d} | prior strokes within 30 mm {len(B):2d} | t=({t[0]:+.1f},{t[1]:+.1f}) mm" if t is not None else f"{r['id']:12s} {r['kind']:6s} painted recent n={n:2d} | matched in prior  0 | prior strokes within 30 mm {len(B):2d}")
open('/tmp/rp/paint_time.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
