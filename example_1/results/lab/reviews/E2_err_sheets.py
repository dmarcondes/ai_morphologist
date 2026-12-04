"""E2_err: one sheet per region error / margin item, plus overviews (w12, w13, w18). Reads /tmp/reviewE2/err/items.json."""
import numpy as np, json, re, textwrap, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from skimage.measure import find_contours
from scipy import ndimage as ndi
B='/lab'; O=f'{B}/organiser_runs/round_2/outputs'; D=f'{B}/data'; OUT='/tmp/reviewE2/err'
_c={}
def load(w,im):
    k=(w,im)
    if k not in _c:
        if len(_c)>8: _c.clear()
        _c[k]=dict(img=np.load(f'{D}/{w}/{im}.npy'),px=json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm'],
                   t=dict(np.load(f'{D}/{w}/{im}_target.npz')),a=dict(np.load(f'{O}/{w}/{im}.npz')))
    return _c[k]
def stretch(a,mask=None):
    v=a[mask] if mask is not None and mask.any() else a
    lo,hi=np.percentile(v,[1,99.5]); return np.clip((a.astype(float)-lo)/max(hi-lo,1),0,1)
def crop(arr,cy,cx,h):
    y0,x0=int(round(cy))-h,int(round(cx))-h; H,W=arr.shape[:2]
    out=np.zeros((2*h,2*h),arr.dtype); ya,xa=max(y0,0),max(x0,0); yb,xb=min(y0+2*h,H),min(x0+2*h,W)
    valid=np.zeros((2*h,2*h),bool)
    if yb>ya and xb>xa: out[ya-y0:yb-y0,xa-x0:xb-x0]=arr[ya:yb,xa:xb]; valid[ya-y0:yb-y0,xa-x0:xb-x0]=True
    return out,valid,y0,x0
def cont(ax,m,color,lw=1.2,ls='-'):
    if m.any():
        for c in find_contours(np.pad(m.astype(float),1),0.5): ax.plot(c[:,1]-1,c[:,0]-1,color=color,lw=lw,ls=ls)
def overlay(ax,d,cy,cx,h,label_mc=True):
    t,a=d['t'],d['a']; px=d['px']
    pm,_,y0,x0=crop(t['mc_mask'],cy,cx,h); cont(ax,pm,'lime',0.9)
    if 'region_mask' in t: rm,_,_,_=crop(t['region_mask'],cy,cx,h); cont(ax,rm,'yellow',1.6)
    lab,_,_,_=crop(a['region_labels'],cy,cx,h); sc=np.asarray(a['region_scores']); thr=float(a['region_threshold'])
    for k in np.unique(lab[lab>0]):
        m=lab==k; ls='-' if sc[k-1]>=thr else ':'; cont(ax,m,'red',1.4,ls)
        yy,xx=np.nonzero(m); ax.text(xx.max()+2,yy.min(),f'k{k} {sc[k-1]:.2f}',color='red',fontsize=10,weight='bold',
                                     bbox=dict(fc='black',alpha=0.5,lw=0))
    mc=np.asarray(a['mc']); mt=float(a['mc_threshold'])
    if len(mc):
        yy,xx=mc[:,0]-y0,mc[:,1]-x0; ins=(yy>=0)&(yy<2*h)&(xx>=0)&(xx<2*h); hi=mc[:,2]>=mt
        r=max(3,0.25/px)  # ~0.5 mm diameter circle
        for y,x in zip(yy[ins&hi],xx[ins&hi]): ax.add_patch(plt.Circle((x,y),r,fill=False,color='red',lw=0.9))
        ax.plot(xx[ins&~hi],yy[ins&~hi],'.',color='deepskyblue',ms=3)
    ax.set_xlim(-0.5,2*h-0.5); ax.set_ylim(2*h-0.5,-0.5)
def scalebar(ax,px,h,mm):
    L=mm/px; ax.plot([2*h*0.05,2*h*0.05+L],[2*h*0.95]*2,color='black',lw=5); ax.plot([2*h*0.05,2*h*0.05+L],[2*h*0.95]*2,color='white',lw=3); ax.text(2*h*0.05,2*h*0.92,f'{mm:g} mm',color='yellow',fontsize=8,bbox=dict(fc='black',alpha=0.6,lw=0))
def down(d,f):
    img=d['img']; H,W=img.shape; Hc,Wc=H//f*f,W//f*f
    s=img[:Hc,:Wc].reshape(Hc//f,f,Wc//f,f).mean((1,3)); return stretch(s,s>np.percentile(s,5)+1)
def whole(ax,d,title,mark=None):
    f=int(np.ceil(max(d['img'].shape)/700)); ax.imshow(down(d,f),cmap='gray',interpolation='bilinear')
    t,a=d['t'],d['a']
    if 'region_mask' in t and t['region_mask'].any():
        for c in find_contours(t['region_mask'][::2,::2].astype(float),0.5): ax.plot(c[:,1]*2/f,c[:,0]*2/f,color='yellow',lw=1.5)
    if len(t.get('mc',[])): ax.plot(t['mc'][:,1]/f,t['mc'][:,0]/f,'.',color='lime',ms=2)
    lab=a['region_labels']; sc=np.asarray(a['region_scores']); thr=float(a['region_threshold'])
    objs=ndi.find_objects(lab)
    for k,sl in enumerate(objs,1):
        if sl is None: continue
        m=lab[sl]==k
        for c in find_contours(np.pad(m.astype(float),1),0.5):
            ax.plot((c[:,1]-1+sl[1].start)/f,(c[:,0]-1+sl[0].start)/f,color='red',lw=1.5,ls='-' if sc[k-1]>=thr else ':')
        cy,cx=ndi.center_of_mass(m); cy+=sl[0].start; cx+=sl[1].start
        ax.add_patch(plt.Circle((cx/f,cy/f),8/ (d['px']*f),fill=False,color='red',lw=1))
        lft=cx>0.8*lab.shape[1]; ax.text(cx/f+(-1 if lft else 1)*8/(d['px']*f),cy/f,f'{sc[k-1]:.2f}',color='red',fontsize=9,weight='bold',
                ha='right' if lft else 'left',bbox=dict(fc='black',alpha=0.5,lw=0))
    if mark is not None:
        ax.add_patch(plt.Rectangle(((mark[1]-mark[2])/f,(mark[0]-mark[2])/f),2*mark[2]/f,2*mark[2]/f,fill=False,color='cyan',lw=1,ls='--'))
    ax.set_title(title,fontsize=9); ax.axis('off')
# causes
causes=[]
for ln in open(f'{B}/work/r2/errors_F.txt'):
    m=re.match(r'(MISS|FALSE)\s+(w\d+)\s+(\S+)\s+(?:target at )?\((\d+),(\d+)\)\s*(.*)',ln.strip())
    if m: causes.append(dict(type=m[1],w=m[2],im=m[3],y=int(m[4]),x=int(m[5]),txt=m[6].lstrip(', ')))
def abbrev(s):
    for a,b in [('painted strokes','strokes'),('single-image score','single'),('registration NFA','reg NFA'),('landmarks','lm'),
                ('registered rule:','reg rule'),('score without the time rules','score w/o time rules'),('border distance','border'),
                ('in its disc:','disc:'),(' answers',' ans'),('group','grp')]: s=s.replace(a,b)
    return s
def cause_of(it):
    c=[c for c in causes if c['type']==it['type'] and c['w']==it['w'] and c['im']==it['im'] and np.hypot(c['y']-it['y'],c['x']-it['x'])<5]
    return (abbrev(c[0]['txt']),np.hypot(c[0]['y']-it['y'],c[0]['x']-it['x'])) if c else (None,None)
items=json.load(open(f'{OUT}/items.json')); report=[]
for i,it in enumerate(items,1):
    w,im=it['w'],it['im']; view,rnd=im.split('_'); other=('MLO' if view=='CC' else 'CC')+'_recent'; prior=view+'_prior'
    d=load(w,im); px=d['px']; cy,cx=it['y'],it['x']
    cause,cd=cause_of(it) if it['type']!='MARGIN' else ('(found target; no entry in errors_F)',0)
    if cause is None: cause='NO MATCHING ENTRY IN errors_F.txt'
    sc='' if it['score'] is None else f" score {it['score']:.2f}"
    if it['type']=='FALSE': extra=f" nearest target {it['dist_mm']:.1f} mm" if it.get('dist_mm') is not None else ' no target in image'
    elif it['type']=='MISS': extra=f" target area {it['area_mm2']:.0f} mm2"
    else: extra=f" (woman's best true region <0.5) target centroid ({it['target_yx'][0]:.0f},{it['target_yx'][1]:.0f})"
    if it['type']=='FALSE' and it.get('second_in_found'): extra+=' [second answer in an already found target]'
    if it['type']=='FALSE' and w in ('w12','w13'): extra+=' [FALSE WOMAN]'
    fn=f"{i:02d}_{it['type']}_{w}_{im}_{cy:.0f}_{cx:.0f}.png"
    fig=plt.figure(figsize=(16,11.2),dpi=100)
    fig.suptitle(f"[{i:02d}] {it['type']}  {w} {im}  centre (y,x)=({cy:.0f},{cx:.0f}){sc}{extra}\nlab cause: "+'\n'.join(textwrap.wrap(cause,170)),fontsize=11,x=0.01,ha='left',y=0.995)
    h=int(round(12/px)); raw,val,_,_=crop(d['img'],cy,cx,h); st=stretch(raw,val)
    ax=fig.add_axes([0.01,0.47,0.32,0.42]); ax.imshow(st,cmap='gray',interpolation='nearest'); scalebar(ax,px,h,5); ax.axis('off'); ax.set_title('(a) recent 24 mm RAW (1-99.5 pct of crop; black outside array = padding)',fontsize=9)
    ax=fig.add_axes([0.34,0.47,0.32,0.42]); ax.imshow(st,cmap='gray',interpolation='nearest'); overlay(ax,d,cy,cx,h); ax.axis('off')
    ax.set_title('(b) overlays: paint green, target yellow, answer regions red (dotted <thr), mc>=thr red circles, mc<thr blue',fontsize=8)
    hz=int(round(4/px)); z,zv,_,_=crop(d['img'],cy,cx,hz)
    ax=fig.add_axes([0.67,0.47,0.32,0.42]); ax.imshow(stretch(z,zv),cmap='gray',interpolation='nearest'); scalebar(ax,px,hz,1); ax.axis('off'); ax.set_title('(c) 8 mm zoom RAW',fontsize=9)
    dp=load(w,prior); hp=int(round(20/dp['px'])); pcy,pcx=cy,cx; note=''
    if dp['img'].shape!=d['img'].shape:  # different array size: shift only (chest-wall column edge kept, rows centred), still no registration
        (Hr,Wr),(Hp,Wp)=d['img'].shape,dp['img'].shape; right=d['img'][:,-20:].mean()>d['img'][:,:20].mean()
        pcy=cy+(Hp-Hr)/2; pcx=cx+(Wp-Wr if right else 0)
        note=f' [prior {Hp}x{Wp} vs recent {Hr}x{Wr}: shifted to ({pcy:.0f},{pcx:.0f}), chest-wall edge aligned]'
    pr,pv,_,_=crop(dp['img'],pcy,pcx,hp); pst=stretch(pr,pv)
    ax=fig.add_axes([0.01,0.01,0.32,0.42]); ax.imshow(pst,cmap='gray',interpolation='nearest'); scalebar(ax,dp['px'],hp,5); ax.axis('off')
    ax.set_title(f'(d) {prior} RAW 40 mm, SAME ARRAY COORDS, NO REGISTRATION'+('' if not note else '\n'+note),fontsize=7)
    ax=fig.add_axes([0.34,0.01,0.32,0.42]); ax.imshow(pst,cmap='gray',interpolation='nearest'); overlay(ax,dp,pcy,pcx,hp); ax.axis('off'); ax.set_title(f'(d) {prior} + paint and answers (no registration)',fontsize=8)
    ax=fig.add_axes([0.67,0.01,0.32,0.42]); whole(ax,load(w,other),f'(e) other view {other}, whole, downsampled: answers red (8 mm circle at centroid), targets yellow, paint green dots',)
    ax.title.set_fontsize(7)
    fig.savefig(f'{OUT}/{fn}'); plt.close(fig)
    report.append((fn,it,cause,cd)); print(fn,'cause match dist',cd)
for w in ['w12','w13','w18']:
    fig,axs=plt.subplots(1,4,figsize=(20,7),dpi=100)
    for ax,im in zip(axs,['CC_recent','MLO_recent','CC_prior','MLO_prior']): whole(ax,load(w,im),f'{w} {im}')
    fig.suptitle(f'{w} overview: answer regions red with score (dotted <thr; circle 8 mm radius at centroid), target regions yellow, paint green dots',fontsize=11)
    fig.tight_layout(); fig.savefig(f'{OUT}/overview_{w}.png'); plt.close(fig)
json.dump([dict(file=f,cause=c,cause_dist_px=cd,**it) for f,it,c,cd in report],open(f'{OUT}/sheets.json','w'),indent=1,default=float)
