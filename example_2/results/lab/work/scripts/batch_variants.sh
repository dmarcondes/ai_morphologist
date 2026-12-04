#!/bin/bash
# ablations, sensitivity and stress tests of the final operator; one line per run in work/tables/variants.tsv
R=run1
run1() { if grep -q "^$1	" work/tables/variants.tsv 2>/dev/null; then echo "skip $1"; else python3 work/scripts/run_variant.py "$@"; fi; }
$R base
$R no_line line_v=false
$R line_sig0.7 'sigmas_v=[0.7]'
$R line_sig1.4 'sigmas_v=[1.4]'
$R line_ms3 'sigmas_v=[0.7,1.0,1.4]'
$R no_thermal --no-thermal
$R no_context --no-context
$R context_em 'context_mode="em"'
$R no_thermal_context_em --no-thermal 'context_mode="em"'
$R no_thermal_no_context --no-thermal --no-context
$R k0_15 k0=15
$R k0_40 k0=40
$R k1max_100 k1_max=100
$R k1max_250 k1_max=250
$R tail_0.2 tail_frac=0.2
$R tail_0.45 tail_frac=0.45
$R a0_0.2 a0=0.2
$R a0_0.45 a0=0.45
$R pi0_0.01 pi0=0.01
$R pi0_0.08 pi0=0.08
$R priorn_0.5 prior_n=0.5
$R priorn_6 prior_n=6
$R link_-4 link=-4
$R link_0 link=0
$R ringhw_0.5 ring_hw=0.5
$R ringhw_1.25 ring_hw=1.25
$R sigt_1 sigma_t=1.0
$R sigt_3 sigma_t=3.0
$R wcap_3 w_cap=3
$R wcap_8 w_cap=8
$R qtail_95_995 'q_tail=[0.95,0.995]'
$R peakmax_250 peak_max=250
$R thr_-1 threshold=-1
$R thr_1 threshold=1
$R conf_-1 conf=-1
$R conf_2 conf=2
$R tf_lwir_grey --tf lwir_grey
$R tf_lwir_greyinv --tf lwir_greyinv
$R tf_rgb_green --tf rgb_green
$R tf_rgb_lowc --tf rgb_lowc
$R tf_rgb_gamma --tf rgb_gamma
$R tf_rgb_blur --tf rgb_blur
$R tf_rgb_jpeg --tf rgb_jpeg
$R tf_thermal_noise --tf rgb_only_noise
$R tf_rgb_log16 --tf rgb_log16
$R shift10 max_shift=10
$R square4 square_orient=4
echo BATCH_DONE
