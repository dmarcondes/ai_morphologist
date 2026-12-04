"""Carry the helper's visual categories (work/tables/error_catalogue.md, made on run final_r1b, ids of
work/tables/errors_final.tsv) over to the errors of the final operator (work/tables/errors_final2.tsv), by frame and
position. Output: work/tables/error_catalogue_final.tsv and counts in work/tables/error_catalogue_final_counts.txt"""
import sys, csv, re, collections
SUF=sys.argv[1] if len(sys.argv)>1 else '2'
cat={}
for line in open('work/tables/error_catalogue.md'):
    if re.match(r'\|\s*[MF]\d{3}\s*\|',line):
        cells=[c.strip() for c in line.strip().strip('|').split('|')]; c=[x for x in cells if re.match(r'^[MF]-',x)]
        if c: cat[cells[0]]=(c[0],cells[-1])
old={r['id']:r for r in csv.DictReader(open('work/tables/errors_final.tsv'),delimiter='\t')}
new=list(csv.DictReader(open('work/tables/errors_final%s.tsv'%SUF),delimiter='\t')); key={}
for i,r in old.items():
    if i in cat: key[(r['frame'],r['kind'],int(r['y'])//4,int(r['x'])//4)]=cat[i]+(i,)
rows=[]; cnt=collections.Counter(); by=collections.defaultdict(collections.Counter)
for r in new:
    k=None
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            kk=(r['frame'],r['kind'],int(r['y'])//4+dy,int(r['x'])//4+dx)
            if kk in key: k=key[kk]
    c=k[0] if k else ('uncatalogued-'+('miss' if r['id'][0]=='M' else 'fa')); cnt[c]+=1
    if r['id'][0]=='M': by[r['time']][c]+=1; by['AP' if r['class'].startswith('ap') else 'AT'][c]+=1
    rows.append((r['id'],r['frame'],r['time'],r['class'],r['radius_px'],r['u_V'],r['u_Th'],r['log_odds'],c,k[1] if k else '',k[2] if k else ''))
with open('work/tables/error_catalogue_final%s.tsv'%('' if SUF=='2' else SUF),'w') as f:
    f.write('id\tframe\ttime\tclass\tradius_px\tu_V\tu_Th\tlog_odds\tcategory\tremark\tid_in_catalogue\n')
    for r in rows: f.write('\t'.join(str(v) for v in r)+'\n')
out=['final misses %d, false alarms %d'%(sum(r[0][0]=='M' for r in rows),sum(r[0][0]=='F' for r in rows)),'all: '+str(dict(sorted(cnt.items())))]
for g in ['morning','noon','afternoon','AP','AT']: out.append(g+': '+str(dict(sorted(by[g].items()))))
oldm={(r['frame'],int(r['y']),int(r['x'])):i for i,r in old.items() if i[0]=='M'}; newm={(r['frame'],int(r['y']),int(r['x'])) for r in new if r['id'][0]=='M'}
rec=[i for k,i in oldm.items() if k not in newm]; out.append('catalogued misses found by the final operator: %d %s'%(len(rec),dict(collections.Counter(cat[i][0] for i in rec if i in cat))))
open('work/tables/error_catalogue_final_counts%s.txt'%('' if SUF=='2' else SUF),'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
