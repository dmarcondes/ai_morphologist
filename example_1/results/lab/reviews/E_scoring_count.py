# E_scoring_count.py : independent re-count of region/woman errors from organiser outputs (reviewer E)
import numpy as np, json, pickle, csv, os, sys
from scipy import ndimage as ndi
L='/lab'; R=L+'/organiser_runs/round_1'; O='/tmp/reviewE/scoring'
IM=['CC_recent','MLO_recent','CC_prior','MLO_prior']; REC=IM[:2]
W=['w%02d'%i for i in range(1,39)]
S8=np.ones((3,3),bool)
data={}   # per (w,im): answer regions (all labels), targets
tgt_rows=[]; chk=[]; mcrows=[]; cmp=[]
for w in W:
    pk=pickle.load(open(f'{L}/work/final_out/{w}.pkl','rb'))
    lg=json.load(open(f'{R}/logs/{w}.json'))
    for im in IM:
        o=np.load(f'{R}/outputs/{w}/{im}.npz'); t=np.load(f'{L}/data/{w}/{im}_target.npz')
        px=json.load(open(f'{L}/data/{w}/{im}.json'))['pixel_size_mm']
        lab=o['region_labels']; sc=np.asarray(o['region_scores'],float); thr=float(o['region_threshold'])
        n=int(lab.max()); yy,xx=np.nonzero(lab); lv=lab[yy,xx]
        cnt=np.bincount(lv,minlength=n+1); sy=np.bincount(lv,yy,minlength=n+1); sx=np.bincount(lv,xx,minlength=n+1)
        assert len(sc)==n, (w,im,len(sc),n)
        regs=[dict(k=k,cy=sy[k]/max(cnt[k],1),cx=sx[k]/max(cnt[k],1),score=float(sc[k-1]),empty=(cnt[k]==0),area=int(cnt[k])) for k in range(1,n+1)]
        # comparison with lab pkl
        p=pk[im]; pr=p['regs']
        mco=np.asarray(o['mc'],float); mcp=np.asarray(p['mc'],float)
        same_mc=mco.shape==mcp.shape and np.array_equal(mco,mcp)
        mcmax=float(np.abs(mco-mcp).max()) if mco.shape==mcp.shape and mco.size else (0.0 if mco.shape==mcp.shape else np.nan)
        dc=ds=0.0
        if len(pr)==n:
            for r,q in zip(regs,pr):
                dc=max(dc,np.hypot(r['cy']-q[0],r['cx']-q[1])); ds=max(ds,abs(r['score']-q[2]))
        cmp.append(dict(woman=w,image=im,mc_rows_org=len(mco),mc_rows_lab=len(mcp),mc_identical=same_mc,mc_maxabsdiff=mcmax,
             n_regions_org=n,n_regions_lab=len(pr),max_centroid_diff_px=dc if len(pr)==n else np.nan,max_score_diff=ds if len(pr)==n else np.nan,
             mc_thr_diff=abs(float(o['mc_threshold'])-float(p['mc_threshold'])),reg_thr_diff=abs(thr-float(p['region_threshold']))))
        # calcifications
        mthr=float(o['mc_threshold']); nmc=int((mco[:,2]>=mthr).sum()) if mco.size else 0
        mcrows.append(dict(woman=w,image=im,mc_answered=nmc,log=lg['per_image'][im].get('calcifications_answered'),
             paint_px=int(t['mc_mask'].sum()),paint_rows=len(t['mc'])))
        # targets
        rm=t['region_mask']; c8,n8=ndi.label(rm,S8); c4,n4=ndi.label(rm); holes=int(ndi.binary_fill_holes(rm).sum()-rm.sum())
        tg=[]
        fo=ndi.find_objects(c8)
        for j in range(1,n8+1):
            sl=fo[j-1]; mm=c8[sl]==j; m=(sl,mm)
            ys,xs=np.nonzero(mm); area=len(ys)
            er=mm&~ndi.binary_erosion(mm); by,bx=np.nonzero(er)
            h,wd=mm.shape; fill=area/(np.pi/4*h*wd)   # area vs inscribed ellipse of bbox (=1 for a disc/ellipse)
            tg.append(dict(id=j,area=area,by=by+sl[0].start,bx=bx+sl[1].start,mask=m,sl=sl,diam=2*np.sqrt(area/np.pi)*px,
                           bbox=(h,wd),fill=fill))
        if im in REC or n8: chk.append(dict(woman=w,image=im,targets_8conn=n8,targets_4conn=n4,hole_px=holes,
             fills=';'.join('%.2f'%g['fill'] for g in tg),bbox_aspect=';'.join('%.2f'%(max(g['bbox'])/min(g['bbox'])) for g in tg)))
        data[(w,im)]=dict(px=px,thr=thr,regs=regs,tg=tg)
    print(w,flush=True,file=sys.stderr)

def dist(r,g,px):
    y,x=int(round(r['cy'])),int(round(r['cx']))
    # inside test on the pixel containing the centroid
    sl,mm=g['mask']; yy,xx=y-sl[0].start,x-sl[1].start
    if 0<=yy<mm.shape[0] and 0<=xx<mm.shape[1] and mm[yy,xx]: return 0.0
    return float(np.sqrt(((g['by']-r['cy'])**2+(g['bx']-r['cx'])**2).min())*px)

for d in data.values():
    for r in d['regs']:
        r['dists']=[dist(r,g,d['px']) for g in d['tg']]

def count(delta=0.0):
    res={}; per=[]
    for w in W:
        tn=nf=fa=0; nans=0
        for im in REC:
            d=data[(w,im)]; thr=d['thr']+delta
            ans=[r for r in d['regs'] if r['score']>=thr and not r['empty']]
            nans+=len(ans); cand={}
            for r in ans:
                r_m=None
                if r['dists']:
                    j=int(np.argmin(r['dists']))
                    if r['dists'][j]<=2.0: r_m=j
                if r_m is not None: cand.setdefault(r_m,[]).append(r)
                else: fa+=1
            for j,lst in cand.items(): fa+=len(lst)-1
            tn+=len(d['tg']); nf+=len(d['tg'])-len(cand)
            if delta==0: per.append((w,im,ans,cand))
        has=tn>0
        res[w]=dict(targets=tn,not_found=nf,false_regions=fa,has=has,diagnosed=nans>0,missed=has and nans==0,false_woman=(not has) and nans>0)
    return res,per

base,per=count(0.0)
# answer table
arow=[]
for (w,im,ans,cand) in per:
    win={id(max(l,key=lambda r:r['score'])):j for j,l in cand.items()}
    for r in ans:
        d=data[(w,im)]
        arow.append(dict(woman=w,image=im,label=r['k'],score=round(r['score'],4),cy=round(r['cy'],2),cx=round(r['cx'],2),
            matched=('T%d'%(d['tg'][win[id(r)]]['id']) if id(r) in win else 'false'),
            nearest_target_mm=(round(min(r['dists']),2) if r['dists'] else 'none')))
trow=[]
for w in W:
    for im in REC:
        d=data[(w,im)]; ans=[r for r in d['regs'] if r['score']>=d['thr']]
        found={a['matched'] for a in arow if a['woman']==w and a['image']==im}
        for j,g in enumerate(d['tg']):
            dm=min((r['dists'][j] for r in ans),default=None)
            trow.append(dict(woman=w,image=im,target=g['id'],area_px=g['area'],equiv_diam_mm=round(g['diam'],2),
                found=('T%d'%g['id']) in found,nearest_answer_centroid_mm=(round(dm,2) if dm is not None else 'none')))
    for im in IM[2:]:
        if data[(w,im)]['tg']: print('WARNING target on prior',w,im)
prior=[dict(woman=w,CC_prior=sum(r['score']>=data[(w,'CC_prior')]['thr'] for r in data[(w,'CC_prior')]['regs']),
            MLO_prior=sum(r['score']>=data[(w,'MLO_prior')]['thr'] for r in data[(w,'MLO_prior')]['regs'])) for w in W]
def wcsv(name,rows):
    with open(f'{O}/{name}.csv','w',newline='') as f:
        cw=csv.DictWriter(f,fieldnames=list(rows[0].keys())); cw.writeheader(); cw.writerows(rows)
    with open(f'{O}/{name}.md','w') as f:
        k=list(rows[0].keys()); f.write('| '+' | '.join(k)+' |\n|'+'---|'*len(k)+'\n')
        for r in rows: f.write('| '+' | '.join(str(r[x]) for x in k)+' |\n')
wcsv('answer_regions',arow); wcsv('target_regions',trow); wcsv('prior_regions',prior); wcsv('target_check',chk)
wcsv('mc_counts',mcrows); wcsv('org_vs_lab',cmp)
# compare with organiser
org={r['woman']:r for r in csv.DictReader(open(f'{R}/errors_by_woman.csv'))}
dis=[]; wrows=[]
for w in W:
    b=base[w]; o=org[w]
    pairs=[('targets',b['targets'],int(o['target_regions'])),('not_found',b['not_found'],int(o['target_regions_not_found'])),
           ('false_regions',b['false_regions'],int(o['false_regions'])),('has',b['has'],o['has_suspicious_region']=='True'),
           ('diagnosed',b['diagnosed'],o['diagnosed']=='True'),('missed',b['missed'],o['woman_missed']=='True'),('false_woman',b['false_woman'],o['woman_false']=='True')]
    for nm,a,c in pairs:
        if a!=c: dis.append((w,nm,a,c))
    maxs=[r['score'] for im in REC for r in data[(w,im)]['regs']]
    wrows.append(dict(woman=w,has_target=b['has'],targets=b['targets'],not_found=b['not_found'],false_regions=b['false_regions'],
        missed=b['missed'],false_woman=b['false_woman'],max_recent_score=(round(max(maxs),3) if maxs else 'none'),n_recent_labels=len(maxs)))
wcsv('errors_by_woman_E',wrows)
tot=lambda res:dict(targets=sum(r['targets'] for r in res.values()),not_found=sum(r['not_found'] for r in res.values()),
    false_regions=sum(r['false_regions'] for r in res.values()),missed=sum(r['missed'] for r in res.values()),false_women=sum(r['false_woman'] for r in res.values()))
out=dict(base=tot(base),disagreements=dis,summary=json.load(open(f'{R}/summary.json')))
sh=[]
for dl in [-1,-0.5,-0.25,0.25,0.5,1]:
    r,_=count(dl); t=tot(r)
    flips=[(w,k,base[w][k],r[w][k]) for w in W for k in ['not_found','false_regions','missed','false_woman'] if r[w][k]!=base[w][k]]
    sh.append(dict(delta=dl,**t,flips=flips))
out['shifts']=sh
thrs=sorted({data[k]['thr'] for k in data}); out['region_thresholds']=thrs
out['mc_thresholds']=sorted({float(np.load(f'{R}/outputs/{w}/{im}.npz')['mc_threshold']) for w in W for im in IM})
json.dump(out,open(f'{O}/result.json','w'),indent=1,default=str)
print(json.dumps(out,indent=1,default=str))
