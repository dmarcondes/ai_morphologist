"""How many bodies of one session and one size group have mean colours that agree?  From the helper's per-site table
(reviews/P3_results_cat_colour.md, N1/F1: mean and sd of log colour minus frame median). Distance between two bodies = Euclidean distance of
their mean colours divided by the pooled within-body sd (root mean of the sd columns of the two). Largest group with all pairwise distances < d."""
import re, numpy as np, itertools
rows=[]
for l in open('/lab/reviews/P3_results_cat_colour.md'):
    m=re.match(r'\| (morning|noon|afternoon):(\d+) \| (\w+) \| ([\d.]+) \| (\d+) \| ([\d.]+) \| ([-\d.]+) \| ([-\d.]+) \| ([-\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|',l)
    if m:
        g=m.groups(); rows.append((g[0],int(g[1]),g[2],float(g[3]),int(g[4]),np.array(g[6:9],float),np.array(g[9:12],float)))
seen=set(); R=[]
for r in rows:
    if (r[0],r[1]) not in seen: seen.add((r[0],r[1])); R.append(r)
print(len(R),'sites read')
for sess in ('morning','noon','afternoon'):
    for grp,sel in (('AT-sized (rel>0.7)',lambda r:r[3]>0.7),('AP-sized',lambda r:r[3]<=0.7)):
        S=[r for r in R if r[0]==sess and sel(r) and r[4]>=5]
        n=len(S); D=np.zeros((n,n))
        for i,j in itertools.combinations(range(n),2):
            sd=np.sqrt((np.mean(S[i][6]**2)+np.mean(S[j][6]**2))/2); D[i,j]=D[j,i]=np.linalg.norm(S[i][5]-S[j][5])/sd
        out=[]
        for d in (2.0,3.0,4.0):
            best=()
            for k in range(n,1,-1):
                for c in itertools.combinations(range(n),k):
                    if all(D[i,j]<d for i,j in itertools.combinations(c,2)): best=c;break
                if best: break
            out.append('d<%.1f: %d (%s)'%(d,len(best),','.join(str(S[i][1]) for i in best)))
        print('%-9s %-18s bodies %2d | largest group with all pairwise distances '%(sess,grp,n)+' ; '.join(out))
