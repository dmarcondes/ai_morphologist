## 6. Built, measured, not adopted

Counts are missed / false regions / women missed / false women on the 38 women. The history of the earlier detectors (difference-of-Gaussians candidates, flank top-hat, ridge penalty, area-opening cells, a fourth length of 60 px, solidity of bodies, grey ratio host/grain) is in `work/STATE.md` with their scripts; none of them is in the operator.

| what | derived from | result | why not adopted | files |
|---|---|---|---|---|
| negative-binomial (Cox) local null: counts over-dispersed with c² measured on priors by a local K-function (0.14–0.31 for r ≥ 2 mm) | M4/C5: tissue grains cluster | 8 / 17 / 0 / 6 at score ≥ 0 (binomial: 4 / 28 / 0 / 6; the binomial at score ≥ 1 gives 9 / 16 / 0 / 4, `grp7_KsigD.txt`) | same error curve as raising the threshold: real clusters and texture share the over-dispersion | `disp1.py`, `disp2.py`, `ablate7.txt` (A_cox) |
| absorption by any coarser host of higher score (not only detected hosts) | M5 | 6 / 24 / 0 / 6 | tissue blobs absorb real clusters lying on them (w08 MLO) | `ablate7.txt` (A_crossS) |
| absorption by half-contrast bodies of the same octave in place of the resolution criterion | M5 | 3 / 27 / 0 / 7 single view; kept the criterion with a proof (Prop. 7) | no clear difference; one fewer mechanism | `ablate7.txt` (A_body) |
| groups of two (KMIN = 2) | w03 MLO | 4 / 29 / 0 / 6 single view; 4 / 19 / 0 / 4 full rule (KMIN 3: 4 / 18 / 0 / 4) | the pair of w03 MLO is still not meaningful | `grp7_K2.txt`, `tv8_K2.txt` |
| temporal test on counts: p-value of the recent count in the disc given the prior count at the registered place | M8 | targets: p ≤ 0.05 for 19 of 36, > 0.5 for 2; false regions: 5 of 21 and 7 of 21 | separates too little; registration at 15 mm makes the prior count noisy | `time7.py`, `time7.txt` |
| Bayes factor "stable" against "new or increasing" from the count of prior particles at the registered place (Poisson models) | M8 | factor > 1 for 22 of 36 targets and 13 of 21 false regions; > 3 for one region | no separation: a count in a disc of 15 mm says too little | `time9.py`, `time9.txt` |
| stability with a margin (prior score ≥ recent − 1, − 2) | M8 | 5 / 16 / 0 / 4; 6 / 16 / 0 / 4 (single view; margin 0: 4 / 18 / 0 / 5) | loses targets that grew | `time10.txt` |
| constellation matching without the one-to-one condition | M8 | 8 missed, one woman missed | wrong (§2.9) | `time11.py`, `time11.txt` |
| old groups removed without the test of increase | M8 | 5 / 15 / 0 / 3 | loses w09 MLO, old and increasing | `time13.txt` |
| unequal split of the allowance (single 0.25, 0.1, 0.01) | §2.11 | 5 / 15 / 0 / 3; 6 / 11 / 1 / 2; 7 / 8 / 2 / 1 (before the constellation rule) | a threshold moved along the error curve, with no reason in the model for the split | `tv8.txt` |
| pair score without the Fisher factor | §2.10 | same decisions | not a bound | `tv8_nofisher.txt` |
| no size-class shift (δ = 0) | M6 | single view 3 / 24 / 0 / 7; full rule 5 / 17 / 1 / 5 | adopted δ = 3.45 from the paint (§2.7); the comparison is given because it is *not* a clear gain in region counts | `ablate7.txt` (A_delta0), `tv8_Ksig.txt` |

Two of these deserve a remark. The over-dispersed null is, in my judgement, the *right* model of C5 and its failure is informative: clustering as such does not separate a suspicious group from fibrous tissue, so the separating variable must be something else (the marks of the points, their alignment; §5.2). And the last row shows that a parameter estimated from the paint, with a derivation, moved the region errors in both directions; I kept it because the estimate does not depend on the operator's answers, and report it as unproven on the region task.
