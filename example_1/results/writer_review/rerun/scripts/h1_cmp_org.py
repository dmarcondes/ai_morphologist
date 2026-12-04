"""H1: compare my evaluate.py csv on organiser_run/outputs with organiser_run/errors_by_woman.csv, woman by woman.
usage: python3 -B h1_cmp_org.py <my_csv> <organiser_csv>"""
import sys, csv
a = {r['woman']: r for r in csv.DictReader(open(sys.argv[1]))}
b = {r['woman']: r for r in csv.DictReader(open(sys.argv[2]))}
keys = ['target_regions', 'target_regions_not_found', 'false_regions', 'has_suspicious_region', 'diagnosed', 'woman_missed', 'woman_false']
nd = 0
print('women in mine', len(a), 'in organiser', len(b), 'only mine', sorted(set(a)-set(b)), 'only organiser', sorted(set(b)-set(a)))
for w in sorted(set(a) & set(b)):
    d = [(k, a[w][k], b[w][k]) for k in keys if a[w][k] != b[w][k]]
    if d: nd += 1; print(w, d)
print(f'{len(set(a) & set(b))} women compared on {keys}; {nd} differ')
