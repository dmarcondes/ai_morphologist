"""Reviewer E3 (constants), item (e): compare the leave-one-session-out tables re-run on copies in the mirror
(/tmp/revE3/const/root/work/r3/tables/loso_final5.txt, loso_parts_final5.txt, written by the lab's own loso.py and
final/loso_parts.py run there on a copy of cache fin2 and cfg_final5) with the lab's tables (work/r3/tables/), line by
line, and print both.
  python3 -B reviews/E3_const_loso_cmp.py"""
LAB = '/lab/work/r3/tables/'; MR = '/tmp/revE3/const/root/work/r3/tables/'
for f in ('loso_final5.txt', 'loso_parts_final5.txt'):
    a = open(LAB + f).read().strip().split('\n')
    try: b = open(MR + f).read().strip().split('\n')
    except FileNotFoundError: print(f, ': no re-run table'); continue
    print('=== %s: lab %d lines, re-run %d lines; identical lines: %d ; whole file identical: %s' % (f, len(a), len(b), sum(x == y for x, y in zip(a, b)), a == b))
    for x, y in zip(a, b):
        print(('  same | ' if x == y else '  DIFF | lab:    ') + x)
        if x != y: print('       | re-run: ' + y)
