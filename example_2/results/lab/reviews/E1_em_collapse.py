"""E1: fitted mixture parameters of the final operator on every dev frame (a_V, a_Th, a_S, pi), with the frame's
box counts and the organiser's errors. Finds frames where EM collapses to a=1 (no mine population)."""
import sys, numpy as np, importlib.util, csv, json
from multiprocessing import Pool
L='/lab/'
def one(f):
    sp=importlib.util.spec_from_file_location('m_final',L+'operators/final/model.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    rgb=np.load(L+f'data/{f}/rgb.npy'); lw=np.load(L+f'data/{f}/lwir.npy')
    V,Th=m.statistics(rgb,lw); laws={'V':m.BandLaw(V),'Th':m.BandLaw(Th)}
    c=np.concatenate([p for Lw in laws.values() for p in Lw.pk]); c=c[np.lexsort((c[:,1],c[:,0]))]
    band=np.digitize(c[:,2],[m.PARAMS['radii'][a] for a,_ in m.PARAMS['bands']])-1
    U=np.column_stack([Lw.evidence(c,band) for Lw in laws.values()]); lo,a,pi=m.mixture(U,band)
    ob,d=m.detect(rgb,lw,return_all=True)
    return dict(frame=f,a_V=a[0],a_Th=a[1],a_S=(d['a'][2] if len(d['a'])>2 else np.nan),pi=';'.join('%.4f'%p for p in d['pi']),n_ans=int((ob[:,2]>=0).sum()),top_uV=float(np.sort(U[:,0])[-1]))
if __name__=='__main__':
    fr=['f%04d'%i for i in range(1,218)]
    with Pool(4) as p: R=p.map(one,fr)
    E={r['frame']:r for r in csv.DictReader(open(L+'organiser_runs/round_1/errors_by_frame.csv'))}
    for r in R:
        e=E[r['frame']]; r.update(tod=json.load(open(L+f"data/{r['frame']}/frame.json"))['time_of_day'],n_ap=e['mines_ap'],n_at=e['mines_at'],ap_missed=e['ap_missed'],at_missed=e['at_missed'],false=e['false_mines'])
    w=csv.DictWriter(open('/tmp/revE_me/em_frames.csv','w'),fieldnames=R[0].keys()); w.writeheader(); w.writerows(R)
    col=[r for r in R if r['a_V']>0.9 and r['a_Th']>0.9]
    print('frames with a_V>0.9 and a_Th>0.9:',len(col)); 
    for r in col: print(r)
    nb=sum(int(r['n_ap'])+int(r['n_at']) for r in col); nm=sum(int(r['ap_missed'])+int(r['at_missed']) for r in col)
    print('boxes in collapsed frames',nb,'missed there',nm)
    print('a_V quantiles',np.percentile([r['a_V'] for r in R],[0,10,50,90,100]).round(3))
