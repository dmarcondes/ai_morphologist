# k20_r2_tab.py [sweep dir=sweep2] [script=k20_r2.sh] : table of the round-2 sensitivity sweep (work/r2/sweep2/eval_*.txt, written by k20_r2.sh): counts and the regions that change.
import glob, os, re, sys
SW = sys.argv[1] if len(sys.argv) > 1 else 'sweep2'; SH = sys.argv[2] if len(sys.argv) > 2 else 'k20_r2.sh'
order = [l.split()[0] for l in open(f'work/scripts/{SH}').read().split("<<'L'\n")[1].split('\nL\n')[0].splitlines() if l.strip()]
sets = {l.split()[0]: ' '.join(l.split()[1:]) for l in open(f'work/scripts/{SH}').read().split("<<'L'\n")[1].split('\nL\n')[0].splitlines() if l.strip()}
print('| setting | missed / false / women missed / false women / priors | regions gained (+) and lost (-) on recent images against the adopted run |'); print('|---|---|---|')
for t in order:
    f = f'work/r2/{SW}/eval_{t}.txt'
    if not os.path.exists(f): print(f'| {t} | (not run) | |'); continue
    L = open(f).read().splitlines(); m = re.match(r'(\d+) missed / (\d+) false / (\d+) women missed (\[.*?\]) / (\d+) false women (\[.*?\]) / (\d+) regions on priors', L[0])
    ch = [l.strip() for l in L if l.startswith('  + ') or l.startswith('  - ')]; rec = [c for c in ch if 'recent' in c]; npri = len(ch)-len(rec)
    print(f"| {sets[t] or 'adopted'} | {m.group(1)} / {m.group(2)} / {m.group(3)} {m.group(4) if m.group(3) != '0' else ''} / {m.group(5)} {m.group(6)} / {m.group(7)} | " + '; '.join(c.replace('_recent', '') for c in rec) + (f' (and {npri} on priors)' if npri else '') + ' |')
