# Calcifications and suspicious groups in screening mammograms: a morphological and a-contrario operator

Final report of the lab. Operator: `operators/final/` (`operator.py`, `run(unit)`). Every number below comes from a script in `work/scripts/` whose output is the file named in brackets next to it; §9 maps them.

## 0. Summary and standing

**What was built.** An operator with no trained part, in six steps that follow from a model of the image (§1.4): (i) a noise-equalising anamorphosis, after which a contrast is a number of noise units at every grey level; (ii) a thin top-hat and length contrasts, which measure how far a bright detail stands above everything longer than itself; (iii) an a-contrario score of each grain against the grains of its own image; (iv) the reduction of grains to one particle per calcified object; (v) a-contrario groups of particles under a global and a local null; (vi) two tests of time (a group at least as significant before, or whose every calcification was already there and has not increased, is not an answer) and a test of two views (a group seen in both views at the same nipple distance). Twelve propositions state what each step computes under the model, with proofs or, for two known results, references (§2).

**Result on the 38 women given** [`work/final_eval.txt`, end-to-end run of the delivered operator]:

| error kind | count |
|---|---|
| target regions not found | 4 of 39 |
| false regions | 15 |
| women with regions and no answer | 0 of 19 |
| women without regions and an answer | 3 of 19 (w10, w12, w38) |

This is not zero error, and none of these numbers is a test result: the 38 women are the only data, the model was built by looking at them, and two rules were added after reading single errors on them (absorption only by detected hosts, §2.7, after the miss of w08 MLO; the constellation rule of §2.9, after the false region of w30: it removes three regions). I expect the sealed test set to be worse, mainly in false regions: the group test finds groups of calcium, and what separates a suspicious group from a benign one in this operator is only time and the allowance of false alarms.

**Calcifications** [`work/mcstats.txt`]. Of the 1330 strokes of paint, 554 are answered (42 %); of the 812 strokes of diameter ≥ 0.3 mm, 540 (67 %); of the 469 strokes below 0.2 mm, 4. For these smallest strokes I show that the image holds nothing under them that differs from the tissue 60 pixels away (§5.3), so I count them out of reach of any operator working on these pixels. 672 answers lie in paint and 747 outside on the painted images; I could not judge from the images how many of the latter are unpainted calcium (some certainly are, §1.2).

**What is explained and what is not.** Explained, in the sense of the prompt: the anamorphosis, the top-hat, the dynamics pre-selection (shown to lose nothing), the length contrasts, the scores and the three families of a-contrario tests, each with a proved bound; the thresholds ln 12, 0, and the allowances are the conventions "one expected false answer". Estimated from data by named estimators: the noise law of each image, N and b of each cell of each image, the registration tolerances, the size-class shift (from the paint), the exclusion distance (from the regions). Not explained: sixteen constants set by judgement (§3, class J), most of them in the front end, whose sensitivity I measured only in part; and the grain null, whose bound is exceeded about threefold on unpainted images (§2.6).

**Unfinished.** All 4 misses and all 15 false regions have a cause I can name in the image (§5). For none of them have I shown that the image cannot tell it from a right answer, so by the standard of the lab they are unfinished work, not errors out of reach. The remedies I did build and measure without gain are in §6; those I did not build are in §7.
