#!/bin/bash
# E2_const: re-run copies of the lab's estimation scripts with outputs redirected to /tmp/revE2/const (lab untouched).
# bash reviews/E2_const_rerun.sh   (from the lab root)
set -e
O=/tmp/revE2/const; mkdir -p $O
export PYTHONDONTWRITEBYTECODE=1
sed -e "s#work/r2/cache/prior_%s.pkl#$O/prior_%s.pkl#" -e "s#work/r2/tables/hyper_%s.txt#$O/hyper_%s.txt#" work/r2/pipe/hyper3.py > $O/hyper3_copy.py
sed -e "s#work/r2/cache/layout_%s.pkl#$O/layout_%s.pkl#" -e "s#work/r2/tables/hyper_layout_%s.txt#$O/hyper_layout_%s.txt#" work/r2/pipe/hyper_layout.py > $O/hyper_layout_copy.py
grep -c "$O" $O/hyper3_copy.py $O/hyper_layout_copy.py
python3 -B $O/hyper3_copy.py c8_A > /dev/null
python3 -B $O/hyper_layout_copy.py c10_P > /dev/null
diff $O/hyper_c8_A.txt work/r2/tables/hyper_c8_A.txt && echo "hyper_c8_A.txt reproduced byte-identical"
diff $O/hyper_layout_c10_P.txt work/r2/tables/hyper_layout_c10_P.txt && echo "hyper_layout_c10_P.txt reproduced byte-identical"
python3 -B -c "
import pickle,numpy as np
a=pickle.load(open('$O/prior_c8_A.pkl','rb')); b=pickle.load(open('work/r2/cache/prior_c8_A.pkl','rb'))
print('prior_c8_A.pkl equal:', all(np.allclose(a[k],b[k],rtol=0,atol=1e-12) for k in a))
a=pickle.load(open('$O/layout_c10_P.pkl','rb')); b=pickle.load(open('work/r2/cache/layout_c10_P.pkl','rb'))
print('layout_c10_P.pkl equal:', a==b, b)"
for r in c8_A c8_P c10_P; do python3 -B work/r2/pipe/cbar.py $r; done > $O/cbar_lab.txt
cat $O/cbar_lab.txt
