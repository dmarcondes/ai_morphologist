import pickle, json, sys, numpy as np
runs = sys.argv[1]
cols = json.load(open(runs + '/columns.json'))['COLS']
d = pickle.load(open(runs + '/w25/internals.pkl', 'rb'))
r = d['CC_recent']; o = r['o']
C = {c: i for i, c in enumerate(cols)}
m = (np.abs(o[:, 0] - 2133) < 3) & (np.abs(o[:, 1] - 1239) < 3)
for row in o[m]:
    print({c: repr(float(row[C[c]])) for c in ('y', 'x', 'oct', 'W', 'T8', 'T15', 'T30')})
for g in d['LOG']['CC_recent']['groups']:
    t = g[4]
    if t and 'pe' in t and abs(g[0]-2100) < 3: print('w25CC pe', repr(t['pe']), 'pa', repr(t['pa']))
