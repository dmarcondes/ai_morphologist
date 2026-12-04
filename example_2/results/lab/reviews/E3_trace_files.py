"""E3 trace: check existence of scripts/outputs named in FINAL_REPORT §7 and §10,
and whether the named scripts mention the output names (read-only)."""
import os, glob, re, subprocess
R = '/lab'
T = R + '/work/r3/tables/'
def ex(p):
    hits = glob.glob(p)
    return hits
scripts = {
 'operators/final/': 'operators/final', 'work/r3/final/port_check.py':0, 'work/r3/final/op_check.py':0,
 'work/r3/layout/':0, 'work/r3/stats/modelR_fit.py':0, 'work/r3/final/registration_eval.py':0,
 'work/r3/final/modes.py':0, 'work/r3/tailshape.py':0, 'work/r3/calib.py':0, 'work/r3/chain.py':0,
 'work/r3/hyper.py':0, 'work/r3/sens.py':0, 'work/r3/final/final_run.py':0, 'work/r3/final/final_tables.py':0,
 'work/r3/final/boot_sites.py':0, 'work/r3/lab.py':0, 'work/r2/tests/run_tests.py':0,
 'work/r3/tests/run_instruments.py':0, 'work/r3/r3_composites.py':0, 'work/r3/final/harness_pairs.py':0,
 'work/r3/final/ladder_instr.py':0, 'work/r3/loso.py':0, 'work/r3/final/loso_parts.py':0, 'work/r3/final/loso_r2.py':0,
 'work/r3/ladder.py':0, 'work/r3/quick.py':0, 'work/r3/r6.py':0, 'work/r3/final/gate_tests.py':0,
 'work/r3/final/cfg_on_sets.py':0, 'work/r3/final/remeasure.py':0, 'work/r3/stats/':0, 'work/r3/layout/account.py':0,
 'work/r3/final/error_groups.py':0, 'work/r3/final/offsite.py':0, 'work/r3/final/levelset_check.py':0,
 'work/r3/tests/instruments.py':0, 'work/r3/model.py':0, 'work/r3/final/superseded/':0, 'work/lib/evalmines.py':0,
 'reviews/m2_boot.py':0,
}
for s in scripts:
    print('SCRIPT', s, 'EXISTS' if os.path.exists(R+'/'+s) else 'MISSING')
outs = ['op_check_final_r3.txt','mines_in_view_repaired.txt','visibility_repaired.md','modelR_results.md',
 'registration_final_r3.txt','modes_final_r3.txt','tailshape_base.txt','calib_final5.txt','passes_final3.txt',
 'chain_pl_founder.txt','sens_final5.txt','final_final_r3.txt','cmp_r2_final_r2__final_r3.txt','boot_sites_*.txt',
 'instr_final_r3_*.md','instr_final_r2_*.md','harness_pairs_final_r3.txt','r3_composites_final5.txt','ladder_instr_*.txt',
 'loso_final5.txt','loso_final5_pairs.txt','loso_parts_final5.txt','ladder_inf.txt','r6_final3.txt','gate_tests_*.txt',
 'cfg_on_sets_*.txt','remeasure_final.txt','*_results.md','cmp_*.txt','account_final_r3.*','error_groups_final_r3.txt',
 'levelset_check_final_r3.txt',
 # §7/§4/§6/§8 citations
 'th3_report.txt','r3_composites_ref3.txt','gate_tests_final3__final5.txt','gate_tests_final3__final4.txt',
 'instr_final_r3_implants.md','instr_final_r3_cover.md','ladder_instr_cover_100.txt','r4_stress.txt','colour3_results.md',
 'cfg_on_sets_final3__final4.txt','cfg_on_sets_final4__final5.txt','thermal3_results.md','th3_pairs.txt',
 'instr_final_r3_founder_implants.md','instr_r3_visible_implants.md','dome3_results.md','r9_runs.log','dot3_results.md',
 'quick_g_two2.txt','cmp_final3__g_two2.txt','r11_misfire.txt','account_final_r3_offsite.txt','offsite_origin_final_r3.txt',
 'account_final_r3.md']
for o in outs:
    h = ex(T+o)
    print('OUT', o, len(h), ' '.join(os.path.basename(x) for x in h[:8]) if h else 'MISSING in work/r3/tables')
print('OUT work/r2/tables/tests_final_r3.md', os.path.exists(R+'/work/r2/tables/tests_final_r3.md'))
