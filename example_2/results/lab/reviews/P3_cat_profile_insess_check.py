"""Pipeline check (not part of the LOSO result): score 10 frames with templates of their OWN session and compare the
boxed-vs-not-boxed AUC with the LOSO scores. Needs the score stage of P3_cat_profile.py first.
Run: python3 reviews/P3_cat_profile_insess_check.py   (scratch: /tmp/P3prof/insess/)"""
import os; os.makedirs("/tmp/P3prof/insess", exist_ok=True)
import sys; sys.argv=['x']; sys.path.insert(0,'/lab/reviews')
import P3_cat_profile as M, pickle, numpy as np
M.TMP='/tmp/P3prof/insess'
L=M.load_layout(); V=pickle.load(open('/tmp/P3prof/views.pkl','rb'))['views']
fr=['f0090','f0100','f0105','f0115','f0130','f0140','f0030','f0050','f0180','f0200']
for f in fr:
    s=L['frames'][f]['sess']; T=M.build_templates(V,[s]); sids=sorted(T['P1'])
    M.score_frame((f,{v:np.array([T[v][x] for x in sids]) for v in M.VARS},M.frame_scale(L['frames'][f]),np.array([L['sites'][x]['rel_size'] for x in sids])))
for v in ['P1','P2','P3']:
  R={}
  for tag,P in (('in','/tmp/P3prof/insess'),('loso','/tmp/P3prof')):
    pos,neg=[],[]
    for f in fr:
      b=np.load(f'{M.LAB}/data/{f}/frame_target.npz',allow_pickle=True)['boxes']
      m=np.load(f'{M.LAB}/organiser_runs/round_3/outputs/{f}.npz')['mines']
      s=np.load(f'{P}/score_{f}.npz')[f'{v}_S']
      inb=np.stack([(bb[0]-2<=m[:,0])&(m[:,0]<=bb[2]+2)&(bb[1]-2<=m[:,1])&(m[:,1]<=bb[3]+2) for bb in b],1)
      pos+=[s[inb[:,i]].max() for i in range(len(b)) if inb[:,i].any()]; neg+=s[~inb.any(1)].tolist()
    R[tag]=M.auc(pos,neg)
  print(v,'boxed vs not-boxed AUC on 10 frames: in-session templates %.3f, LOSO %.3f (n boxes %d)'%(R['in'],R['loso'],len(pos)))
