"""Reviewer P, reply 1: three checks on material without region targets (priors, women without targets) and on paint.
 (1) pair rate of single-view groups by whether they sit on painted calcium;  (2) reach of calcium landmarks;
 (3) nipple-frame position of the w31 MLO body in the two exams.   Output: /tmp/rp/reply1.txt
 Needs /tmp/rp/dump (reviews/P1_groups_dump.py) and /tmp/rp/strokes.pkl (reviews/P1_paint.py)."""
import sys, os, pickle, numpy as np
sys.path.insert(0,'operators/final'); sys.dont_write_bytecode=True
import views
out=[]; P=lambda *a: out.append(' '.join(str(x) for x in a))
S=pickle.load(open('/tmp/rp/strokes.pkl','rb'))   # (woman, im, y, x, diam_mm, inreg, dist_to_outline_mm, ps)
W=sorted(os.listdir('data')); TW={w for w in W if any(np.load(f'data/{w}/{v}_recent_target.npz')['region_mask'].any() for v in ('CC','MLO'))}
def load(w,im):
    d=pickle.load(open(f'/tmp/rp/dump/{w}_{im}.pkl','rb')); g=views.geometry(d['geo'],d['px'],0.0); return d,g
def groups(w,im):
    d,g=load(w,im); px=d['px']; st=[s for s in S if s[0]==w and s[1]==im and s[4]>=0.3]; res=[]
    for r in d['regions']:
        n=sum(np.hypot(s[2]-r['cy'],s[3]-r['cx'])*px<=r['r']+1.0 for s in st)
        res.append(dict(cy=r['cy'],cx=r['cx'],score=r['score'],k=r['k'],r=r['r'],npaint=n,dn=views.nipple_distance(g,r['cy'],r['cx']) if g else np.nan))
    return res
P('(1) single-view groups (score >= 0) on images without region targets: paired = a group of the other view of the same exam within 20 mm of nipple distance')
rows=[]
for w in W:
    for rnd in ('prior','recent'):
        if rnd=='recent' and w in TW: continue
        G={v:groups(w,f'{v}_{rnd}') for v in ('CC','MLO')}
        for v,o in (('CC','MLO'),('MLO','CC')):
            for a in G[v]:
                partners=[b for b in G[o] if abs(a['dn']-b['dn'])<=20]
                rows.append(dict(w=w,im=f'{v}_{rnd}',painted=a['npaint']>0,paired=len(partners)>0,paired_like=any((b['npaint']>0)==(a['npaint']>0) and b['npaint']>0 for b in partners),r=a['r'],k=a['k'],score=a['score']))
def tab(sel,name):
    R=[x for x in rows if sel(x)]
    for lab,f in (('on painted calcium',lambda x:x['painted']),('no paint under it',lambda x:not x['painted'])):
        q=[x for x in R if f(x)]; n=len(q)
        P(f'  {name:34s} {lab:20s} n={n:3d} paired {sum(x["paired"] for x in q):3d}  paired with a painted group {sum(x["paired_like"] for x in q):3d}  women {len({x["w"] for x in q})}')
tab(lambda x:True,'all'); tab(lambda x:x['im'].endswith('prior'),'priors only'); tab(lambda x:x['im'].endswith('recent'),'recent, women without targets')
tab(lambda x:x['r']>=5.6,'dilute (r >= 5.6 mm)'); tab(lambda x:x['r']<5.6,'tight (r < 5.6 mm)')
for x in rows: P('   ',x['w'],x['im'],'painted' if x['painted'] else 'unpainted','paired' if x['paired'] else 'alone',f"k={x['k']} r={x['r']} score={x['score']:.2f}")
P('\n(2) calcium landmarks by the paint: strokes >= 1 mm per image; a view has landmarks if both exams hold >= 2')
nb=0; nv=0; lst=[]
for w in W:
    c={im:sum(1 for s in S if s[0]==w and s[1]==im and s[4]>=1.0) for im in ('CC_recent','CC_prior','MLO_recent','MLO_prior')}
    ok=[v for v in ('CC','MLO') if c[f'{v}_recent']>=2 and c[f'{v}_prior']>=2]; nb+=len(ok)==2; nv+=len(ok)>=1
    lst.append(f"{w}{'*' if w in TW else ''} {c['CC_recent']}/{c['CC_prior']} {c['MLO_recent']}/{c['MLO_prior']}")
P('  women with landmarks in both views',nb,'in at least one view',nv,'of',len(W)); P('  CC recent/prior, MLO recent/prior (* = woman with targets):'); P('  '+'; '.join(lst))
P('\n(3) w31 MLO body: nipple-frame position, recent (668,2477) and prior (918,2822)')
for im,(y,x) in (('MLO_recent',(668,2477)),('MLO_prior',(918,2822))):
    d,g=load('w31',im); p=(np.array([y,x])-g['off']+0.5)*g['px']-g['nip']; P('  ',im,'nipple (mm, grid frame)',np.round(g['nip'],1),'body minus nipple (dy,dx mm)',np.round(p,1),'distance',round(float(np.hypot(*p)),1))
open('/tmp/rp/reply1.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(l for l in out if not l.startswith('    ')))
