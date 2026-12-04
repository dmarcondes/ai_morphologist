# E_scoring_margin.py : margin lists from /tmp/reviewE/scoring/answer_regions.csv and errors_by_woman_E.csv
import csv
O='/tmp/reviewE/scoring'
a=list(csv.DictReader(open(f'{O}/answer_regions.csv'))); w=list(csv.DictReader(open(f'{O}/errors_by_woman_E.csv')))
tr=sorted((float(x['score']),x['woman'],x['image'][:-7]) for x in a if x['matched']!='false')
fa=sorted((float(x['score']),x['woman'],x['image'][:-7]) for x in a if x['matched']=='false')
print('TRUE',len(tr),', '.join('%.3f %s %s'%t for t in tr)); print('FALSE',len(fa),', '.join('%.3f %s %s'%t for t in fa))
# exact break points: threshold t at which each woman's diagnosis flips = her max recent score
print('women with target, max recent score:',sorted((float(x['max_recent_score']),x['woman']) for x in w if x['has_target']=='True'))
print('women without target with a region:',sorted((float(x['max_recent_score']),x['woman']) for x in w if x['has_target']=='False' and x['max_recent_score']!='none'))
