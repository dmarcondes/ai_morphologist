import numpy as np, json, os, csv
D='/lab/data'
err={r['id'] if 'id' in r else r[list(r.keys())[0]]:r for r in csv.DictReader(open('/lab/organiser_runs/round_3/errors_by_frame.csv'))}
print(list(err.values())[0])
rows=[]
for f in sorted(os.listdir(D)):
    m=json.load(open(f'{D}/{f}/frame.json'))
    t=np.load(f'{D}/{f}/frame_target.npz',allow_pickle=True)
    b=t['boxes'];c=t['classes']
    lw=np.load(f'{D}/{f}/lwir.npy')
    col=float(np.abs(lw[...,0].astype(int)-lw[...,2]).mean())
    at=[i for i in range(len(c)) if str(c[i]).startswith('at')]
    ap=[i for i in range(len(c)) if str(c[i]).startswith('ap')]
    sz=lambda idx: np.median([max(b[i,2]-b[i,0],b[i,3]-b[i,1])+1 for i in idx]) if idx else 0
    e=err[f]
    rows.append((f,m.get('time_of_day'),round(col,1),len(at),len(ap),sz(at),sz(ap),e))
    print(f,m.get('time_of_day')[:4],'col%5.1f'%col,'AT%2d AP%2d'%(len(at),len(ap)),'szAT%5.1f szAP%5.1f'%(sz(at),sz(ap)),' '.join(f'{k}={v}' for k,v in e.items() if k not in('id','frame')))
