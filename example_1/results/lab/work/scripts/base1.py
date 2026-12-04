import sys, numpy as np, json
sys.path.insert(0,'work/lab')
from tab import *; from det3 import COLS; from evalreg import evaluate
from scipy.spatial import cKDTree
import networkx as nx
ci={k:i for i,k in enumerate(COLS)}
def groups(c, px, tau, link_mm, nmin):
    s=c[c[:,ci['u']]>=tau]
    if len(s)<nmin: return []
    tree=cKDTree(s[:,:2]); pairs=tree.query_pairs(link_mm/px)
    g=nx.Graph(); g.add_nodes_from(range(len(s))); g.add_edges_from(pairs)
    out=[]
    for comp in nx.connected_components(g):
        if len(comp)>=nmin:
            idx=list(comp); out.append((s[idx,0].mean(), s[idx,1].mean(), float(len(idx))))
    return out
C={}; PX={}
for w in WOMEN:
    for im in IM[:2]:
        C[(w,im)]=np.load(f'work/cand3/{w}_{im}.npz')['c']; PX[(w,im)]=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
for tau in (6,8,10):
    for link in (1.5,2.5,4.0):
        for nmin in (3,4,5):
            ans={k:groups(C[k],PX[k],tau,link,nmin) for k in C}
            r=evaluate(ans,WOMEN)
            print(f'tau={tau} link={link} nmin={nmin}: targets {r["n_targets"]} missed {r["regions_missed"]} false {r["regions_false"]} | women missed {len(r["women_missed"])} false {len(r["women_false"])}')
