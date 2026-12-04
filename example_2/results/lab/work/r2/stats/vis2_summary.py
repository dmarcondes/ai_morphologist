"""collect the tables of the vis2_* runs: python3 vis2_summary.py RUN... (run names; c4_P = reference)"""
import sys, re, ast
SITES=['morning:10','morning:6','morning:12','morning:9','morning:11']
def acc_name(run): return 'work/r2/tables/account_%s.md'%('vis2_ref_c4_P' if run=='c4_P' else run)
def one(run):
    t=open('work/r2/runs/%s/report.txt'%run).read().splitlines()
    tr=t[0]; m=re.match(r'TRIPLE (\d+) / (\d+) / (\d+).*morn (\S+) \(\d+\)\s+noon (\S+) \(\d+\)\s+afte (\S+) \(\d+\)',tr)
    cat=ast.literal_eval(t[1].split(':',1)[1].strip())
    fx=re.findall(r'(\d+/\d+/\d+)',[l for l in t if l.startswith('at fixed')][0])
    miss={}
    try:
        for l in open(acc_name(run)):
            for s in SITES:
                if l.startswith('| morning | %s ('%s): miss[s]=l.split('|')[5].strip()
    except FileNotFoundError: pass
    return '| %s | %s/%s/%s (%d) | %s | %s | %s | %s | %s | %s | %d | %d | %s |'%(run,m[1],m[2],m[3],int(m[1])+int(m[2])+int(m[3]),m[4],m[5],m[6],fx[0],fx[1],fx[2],cat['non_mine'],cat['unboxed_mine'],' '.join(miss.get(s,'-') for s in SITES))
print('| run | AP/AT/no-box (sum) | morning | noon | afternoon | @45 | @90 | @150 | no-box: non-mine | no-box: unboxed mine | missed m10 m6 m12 m9 m11 |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
for r in sys.argv[1:]:
    try: print(one(r))
    except Exception as e: print('| %s | (%s) |'%(r,e))
