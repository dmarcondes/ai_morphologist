"""Answers on no box (lab's account table of the final run): body size in pixels = rel_size(site) x frame AT size, for those on a physical mine;
and the same for found / missed AP boxes (box size). """
import csv, pickle, numpy as np, collections
L=pickle.load(open('/lab/work/r3/layout/layouts.pkl','rb'))
rows=list(csv.DictReader(open('/lab/work/r3/tables/account_final_r3_answers.tsv'),delimiter='\t'))
print(collections.Counter(r['category'] for r in rows))
out=[]
for r in rows:
    if r['site'] not in('','-1') and r['category'].startswith('a'):
        s=int(r['site']); rel=L['sites'][s]['rel_size'] if s in L['sites'] else np.nan
        out.append((r['sess'],r['site_label'],r['site_class'],rel*float(r['frame_at']),float(r['frame_at']),float(r['score'])))
for se in ('morning','noon','afternoon'):
    px=np.array([o[3] for o in out if o[0]==se]); cl=collections.Counter(o[1] for o in out if o[0]==se)
    print(se,len(px),'answers on unboxed mines; body px quartiles',np.nanpercentile(px,[10,25,50,75,90]).round(1) if len(px) else '', dict(cl))
