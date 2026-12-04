"""assemble reports/FINAL_REPORT.md from the parts and the placeholder values in fills.py; python3 work/r3/report/assemble.py"""
import os, re, importlib.util
d = os.path.dirname(os.path.abspath(__file__)); parts = ['part_0.md', 'part_A.md', 'part_B.md', 'part_C.md', 'part_D1.md', 'part_D2.md', 'part_E.md', 'part_F.md']
sp = importlib.util.spec_from_file_location('fills', os.path.join(d, 'fills.py')); F = importlib.util.module_from_spec(sp); sp.loader.exec_module(F)
txt = '\n\n'.join(open(os.path.join(d, p)).read().strip() for p in parts) + '\n'
for k in sorted(F.FILLS, key=len, reverse=True): txt = txt.replace(k, F.FILLS[k])
left = sorted(set(re.findall(r'\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b', txt)) - {'FINAL_REPORT', 'RESPONSE_2', 'FINAL_REPORT_round1'})
out = os.path.join(d, '..', '..', '..', 'reports', 'FINAL_REPORT.md'); tmp = out + '.tmp'
with open(tmp, 'w') as f: f.write(txt)
os.replace(tmp, out); print('words:', len(txt.split()), ' placeholders left:', left)
