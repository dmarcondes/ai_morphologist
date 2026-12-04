# Digest of reviews E3, S3, P3 and the four round-3 replies

Sources: lab/reports/REVIEW_E_3.md (E), REVIEW_S_3.md (S), REVIEW_P_3.md (P), REVIEW_{E,S,P,M}_3_reply1.md (Er, Sr, Pr, Mr).
"Conceded" means conceded in RESPONSE_3.md (R). Triples are AP missed / AT missed / answers on no box. Organiser's run: 90 / 61 / 142.
Where M is cited, it is only to say how it bears on E/S/P or on what the replies change.

## 1. Claims of the report found false or unsupported

- §0, "the operator can say that a frame is empty: 146 answers on composites without boxed mines, in 31 frames where round 2 answered in 79". That counts frames. Mine-free composites are 146 against 149 (−3 ± 34); by session 79/33/37 → 123/2/21, so the morning rose 56%. Files: `work/r2/tables/tests_final_r3.md`, `tests_final_r2.md`, `E3_minefree_results.md` (E §1). Conceded: yes (R §0.3, check 4).
- §0 summary as a whole. Dev 91/62/138 → 90/61/142 (+2 ± 12.8). Held out 108/76/116 → 91/68/151 (+10 ± 13.3). Few-mine composites 28/23/102 → 32/31/99 (AP +4 ± 1.7, AT +8 ± 3.7). Five degraded thermal renderings: AT +20 to +38 (`harness_pairs_final_r3.txt`). Visible covered (73 frames): 91/157/29 → 96/181/27 (+27 ± 9.6) (E §1). Conceded: yes, "indistinguishable on dev, no better held out, mixed off dev" (R §0.3).
- §6.4 gives round 3's mine-free rates (1.64/0.02/0.36) without round 2's (1.05/0.40/0.63) (E §1). Conceded: yes (R §0.3).
- §0/§7, matched point "+0.8". Read exactly, misses at 138 answers on no box are 152 against 153 (−1). The +0.76 is `cmp` interpolating on a 0.2 grid (`E3_repro_results.md` item 6) (E §1). Conceded: yes (R §1).
- §4.8, the exponential prior on the number of mines: "maximum-entropy law of a positive number with a given mean", filed in §5 as kind E. The January site counts (185 registered frames, 4–21 sites, mean 11.54) reject it. The exponential predicts 28% of frames with 0–3 mines (52 of 185). Gamma(6.16, 0.534) fits better by 95.8 nats, and by 43–102 nats with selection censored or the law truncated at 4 (`E3_const_results.md` §2) (E §2). Conceded: yes, "a convention filed as an estimate" (R §0.4).
- §4.8, the alternative "Gamma … 388 answers" was measured on the old configuration `ref3`. On the delivered model Gamma gives dev 87/55/147 (−4 ± 8.3), mine-free 332 answers in 93 frames, few-mine 28/22/158 (`E3_spacing_results.md` §5) (E §2). Conceded: yes (R §0.4).
- §4.8/§5, "chosen against a test count". Conceded only in part (R §2.3: the composites were named in advance). E withdraws this sentence in part (Er F2).
- §4.8/§6.4, "'no mines' is admitted"; "a prior with its mode at zero does not invent mines". S: all 217 frames hold a box (1 to 16 boxes). The operator's best object is in a box in 215/217 (exceptions f0195, f0197). If 1 frame in 70 were empty, seeing none in 217 has p < 5% (`S3_atleastone.py`) (S §3.3). Conceded: yes (R §0.4, check 2).
- §0 / §6.3 / R7, calibration "0.49 → 0.51, 0.70 → 0.77". E accepts it except for the lowest bin (E §1, `calib_final5.txt`). §6.3's "within about 1.5 binomial errors from 0.05 to 0.95" fails in bin 0.05–0.20 (0.09 → 0.07, n = 2,334, 3.4 errors) (E §6.5). Conceded: yes (R §1). The by-size failure is M's (R §0.1).
- §5, "q_V mean 0.906, sd 0.143" and object q "mean 0.926". `hyper._moments` builds Beta(1+mk, 1+(1−m)k), whose mode is m. Beta(3.90, 1.30) has mean 0.750 and sd 0.174, and the object prior's mean is 0.750. Same error as round 2. The across-frame averages are also mine-weighted, which is unstated (E §6.1). Conceded: yes (R §0.6, check 3).
- §4.8, "9% do not show in the visible statistic" against "−2.9 nats". −2.9 nats is 5.5% (median fitted q_V 0.945); 9% is one minus the prior's mode (E §6.9). Conceded: yes (R §0.6).
- §5, "c = 3.48 … self-consistent". It is the fixed point of stage B on round-2 objects (`object_level='max'`). On delivered objects it is 2.96, which gives 92/59/142 (+0 ± 2.9) (E §6.2). Conceded: yes (R §1).
- §4.6, tail shapes "of the final statistics". They were estimated on cache `base` (round-2 statistics, no registration). On the delivered statistics two thermal bands are 1.08 and 1.09, not 1.07/1.08. Session-out spread is up to 0.10 against pooled ±0.012 (E §6.3). Conceded: yes (R §1, with M's ±0.06 lever: 129 or 227 answers).
- §4.10, spacing laws presented as estimated. They are not the ML fit: a joint fit gains 6.0 nats with the same 7 parameters. PARAMS holds an unreported, unidentified second component (log-normal at ρ ≈ 0.20, weights 0.0011/0.0005/0.0071) (E §6.4). Conceded: yes (R §1: without it 88/61/142).
- §7 R6 b, "anchors moved to random places: +16 ± 4.5". That is one draw (seed 1), the largest of 20. Over 20 draws: +4.8 ± 4.5 (range −1 to +16). Hard-core uniform main group: −1.2 ± 5.0 (E §5). In the lab's favour. Conceded: yes (R §1).
- §7 R6 b, "with the test +6 ± 2.4; sheared 112/100/125". These come from the uncited `gate_tests_final3__soft1.txt`. The cited files give +5 ± 2.6 and 112/100/121 (E §6.6). Conceded: yes.
- §4.10, "P₁ mean 0.64 on dev, 0.21 random". That counts the frames without a main group as 0. Over the 189 frames with a group it is 0.73 (E §5). Conceded: yes.
- §7, the 5% test "passes in 117 frames". It is 115 of 189 (the final3 table says 116) (E §5). Conceded: yes.
- §8.3, f0043 under the test "−17.18". That is the final3 assembly; with the delivered laws it is −10.64 (E §5). Conceded: yes (R §0.10).
- §7 R2, "M's table reproduced: objects 0.49 → 0.59". `calib_base_r2.txt` and `STATE.md` say 0.56; the 0.59 is ladder step 0 (E §6.7). Conceded: yes.
- §8.3, "the foreign-body term would take 2.6 more" in f0043. It is in no file; the only measurement (under the test) is 5.7 (E §6.8). Conceded: yes.
- §6.1, "1.8 s per frame (at most 2.1 s; 0.37 GB)". Organiser: median 3.0 s, max 4.6 s, 363 MB (E §6.10). Conceded: yes.
- "Frames from above about 25 m" has three definitions: 14, 20 and 21 frames (§2/§8.1/§6.4). The "0.15" of §6.4 uses the 20 (E §6.11). Conceded: yes.
- §7 R8 cites the nonexistent `instr_final_r3_founder_implants.md`; the data are in `instr_r3_visible_founder_implants.md` (E §6.12). Conceded: yes.
- Rule 3, numbers with no script:
  - only in STATE/HISTORY: 245/201, 215–220, 1,064, "14 → 20", "197 @138", round 2's −6.4 nats;
  - in no file: "random points 0.36–0.52", "37 decided / 26 not", "some 150 objects";
  - tables with no writer: `op_check_final_r3.txt`, `modelR_results.md` (§10 names `modelR_fit.py`, which writes another file), `passes_final3.txt`, `offsite_origin_final_r3.txt`, `r4_stress.txt`, `r11_misfire.txt`, `r9_runs.log` (E §6.13).
  Conceded: yes.
- §10, "final5 = final_r3" holds only at the threshold; scores differ by up to 0.034. HISTORY rows 37/44/53 are superseded. The few-mine composites at half/double weight (32/30/110, 33/31/83) were measured but not reported (E §6.14). Conceded: yes.
- §7, decision rule "adopted if … no instrument shows harm", applied one way. R4 (model R) was refused on JPEG-40 +25 ± 8.5 measured on 73 frames only (`r4_stress.txt`). R11 was refused at +36 ± 8.3. R7 registration was adopted despite +14 ± 6.9 on dev and covered +28 ± 7.2 (AT +14 ± 4.7, `ladder_instr_cover_100.txt`). The exponential prior was adopted despite covered AT +91 ± 19.5 and camera AT +27 ± 7.3 (E §3). Conceded: yes (R §0.2). For the registration R §2.2 argues an exception, which E accepts as a premise failure (Er F3).
- §7, posterior gate. The camera and rank rows (−19 ± 8.6, −24 ± 10.6) motivated it, so they are not evidence for it. The independent evidence is dev −6 ± 6.9 and held out −13 ± 7.5 (E §3). Conceded: yes (R §0.10).
- §9 / R9, R11 omissions. The R9 over-size answers named in advance (F096 and others) are not reported. The R11 JPEG misfire (fires in 74 of 75 morning frames) is not reported. R1 c's detail filter is in the code but not mentioned (E §11). Conceded: yes (R §0.11, §1).
- §9, "S's forecast is that May's contrasts are weaker and of mixed sign". This misquotes S. The forecast is by session: warm bodies on a cool canopy by day, a January-like morning (S §3.5). Conceded: yes (R §1).
- §2, "the sign follows the body's lightness" omits "at noon" (S §1). Conceded: yes.
- §8.1 (b), noon:15 "thermal zero". P: in f0106, f0107, f0112, f0140 it is the darkest compact thermal region, exactly under a grey disc (P §2.4). Conceded: yes, via M (R §0.8).
- §6.4, camera instrument "86 to 156 AT mines". It re-renders a rendered image and applies the detail filter after equalisation, so this is likely an upper bound, and its worst row (morning AT 42 → 124–190) is no forecast for a dewy May morning (S §3.4). Conceded: yes (R §1). Sr §5 notes that R states "upper bound" as fact although it is only an expectation.
- §8.1 / §11, misses filed as unfinished physical problems. 46/151 outrank every non-mine object of their frame and 78 have at most two above (`S3_missrank.py`, S §3.2). P counts 48/76 (`P3_missscore.py`, P §2.2). Conceded: yes (R §0.12).
- P's round-2 statement "the cut is not the problem; the ranking is" (P §1, §2.2). The best per-frame cut gives 54/48/58 (160 against 293). Conceded: yes (R §1).
- §4.4, "one offset vector per frame" (M7) is only roughly true. Box-based reference AP vs AT agree within 2 px in 22 of 68 frames and move 2–5 px between consecutive frames (S §3.6). Conceded: yes (R §1).
- §4.1/B1, "whitening is the metric of the frame's colour clutter"; M2 "the rim is among the stronger structures". The flower implants defeat these (see §2 and §6) (S §3.1). Conceded: accepted as measured, with S's limits (R §2.9).

## 2. Facts about the images, the targets and the field measured by the referees

- Bodies: the mines are the same 21 bodies in all three sessions, laid again at new places (`P3_fig_same_bodies.png`, catalogues `P3_fig_catalogue_*.png`). The best similarity between sessions matches 6–7 of 20–21 sites, which is chance (`P3_layout_congruence.py`) (P §2.1, §4.1).
- Body sizes relative to the frame's AT size (morning/noon/afternoon) (P §2.1):
  - square plate 1.22/1.21/1.26;
  - white ringed disc 1.15/1.09/1.16;
  - cushion 1.06/1.06/1.07;
  - bar disc 0.91/0.92/0.92;
  - dome 0.88/0.90/0.87;
  - yellow disc 0.76/0.81/0.80.
- Colour between/within-body variance ratio is 6–10 per session. Radial profile correlates 0.81–0.94 with its own body template, and 0.97–0.99 between the noon and afternoon views of one body (`P3_results_cat_colour.md`, `_cat_profile.md`) (P §2.1).
- Look-alikes (Pr §1.2, `P3r_lookalike.py`): the largest group with mean colours pairwise within d = 4 within-body SD is 4/4/4 for AT-sized bodies (the olive ones: noon 7, 9, 12, 13; afternoon 3, 5, 12, 14) and 4/5 for AP-sized (noon/afternoon). At d = 2 it is 2/3/3 AT. S counts three pink AT bodies and two grey ones as near twins (S §4).
- Mine colours are vivid: pink, yellow, blue, pale grey (`S3_fig_catalogue_noon.png`) (S §3.1). The olive bodies' median colour is within 8% of the ground's at noon and afternoon, and 361 of their 376 boxes are found (P §4.6).
- Annotation habit, a step law per body (`P3_boxed_by_scale.py`, `P3_step_law.py`). Wrong views of 2,034 by rule:
  - one cut for all: 231;
  - one per class: 215;
  - one per session × class: 133;
  - one per body (58 cuts): 38, which accounts for 92% of the 470 unboxed views.
  Cuts are 13–23 px for morning AP bodies, about 5–6 px at noon, 5–12 px in the afternoon. The same small white ring is boxed in f0073 and not in f0025. Cuts do not transfer: noon to afternoon is wrong in 31/160 (pooled 34), the other way 74 and 78 of 276 (`P3_step_transfer.py`) (P §2.3).
- Annotator bar by session: noon boxes dots, afternoon from about 9 px, morning from 12–16 px. Fitted bars are worth nothing (292, 294, 309 against 291) (S §3.2).
- Boxes per frame are 1 to 16; 23 frames have three or fewer, on 48 boxes. f0043 (launch point, person and vehicle) has three mines along its lower edge (S §3.3).
- Sites in view follow height: 6 at 5 m (AT size above 45 px), 11 at 10 m, 14–19 between 15 and 25 m. The prior uses one mean, 11.5 (S §3.3).
- Registered frames: 185, with 4–21 sites (mean 11.54). 23 unregistered frames have 1–3 boxes (E §2).
- Unboxed mines answered:
  - 72 of the 1,754 answers (for 1,763 boxes) are on physical mines without a box in that frame (S §3.2);
  - afternoon:16 is answered in 12 unboxed frames; morning:16, 17 times; morning:5 in f0066–f0070 is the strongest thermal object (S §3.2, P §2.3);
  - 43 of 64 morning answers on no box are on unboxed or probable mines (E §4.2a);
  - F059 (f0072, 14.34) at the unboxed morning:22 is the most confident answer of the run (E §4.2a).
- Box slips: M007, M032, M038 (f0014, f0044, f0048) are boxes on no mine (E §4.1h).
- Thermal display regime (`S3_agc.py`, levels occupied of 256, medians) (S §3.4):

| session | levels | frames under 128 | frames at 240+ | median pixel position |
|---|---|---|---|---|
| morning | 112 | 59/75 | 0 | 0.23 |
| noon | 185 | 0/83 | 17 | 0.25 |
| afternoon | 111 | 49/59 | 0 | 0.22 |

  In the morning and afternoon the bottom third of the palette is empty, the display is gain-capped and close to linear. The camera's order (high-pass/low-pass split, equalisation on the low-pass part, high-pass gained apart) was documented in Sr §5 from the FLIR Boson application note r221 for the sister core, not the flown unit.
- No January frame passes the grey branch of the thermal scalar (M §6, via R §1 and Sr §5).
- No sign-reversed halo around large bodies: at most 0.6 clutter SD against cores of 1.4–9, of the expected sign in 4 of 9 bodies (`S3_halo.py`) (S §3.4).
- Thermal form:
  - in the frosty morning none of 12 AT mines is a filled warm disc: 10 are arcs or rings, 2 clusters of warm spots;
  - in f0057, 4 of 6 are crescents opening the same way, opposite the visible shadow (`S3_fig_crescents_f0057.png`);
  - at noon dark bodies are warm discs, pale ones neutral, the two metal ones cold; in the afternoon mostly rings;
  - the morning plastic AT is found at 97% (S §3.5);
  - noon:15's cold hole is wider than the body; the visible rim is at 4.9 px and the thermal extremum at 9.5 px, one band up (Sr §6, from M).
- Sun: in January it never passes 30°. Every January small pale mine has a cast shadow a body-width long; no January frame shows a mine without its shadow (S §2, §3.5).
- Offsets between images:
  - forced box-based offset gives 81/62/144; no offset 94/67/135. +14 boxes (11 AP, one per site over 13 sites) and −6 (3 morning:10) (`S3_reg_results.md`) (S §3.6);
  - registration finds within 2 px of the box offset in 70% of frames (E §3);
  - scale term per session (+2.9%, −1.4%, −0.3% along x on 273 AT boxes in 58 frames, `S3_warp.py`) (S §3.6). The scatter correction is under §5;
  - M's slopes on 1,406 boxes: noon −0.98% y, −1.61% x. The term explains 7.6% of within-frame variance at noon (4.08 → 3.54 px) and 2% otherwise. Boxes with thermal response span SD 65 px in x (Mr fault 1).
- Two cameras (thermal core + action camera): boresight error is 4–18 cm per 0.5° at 5–20 m, and exposure timing is about 10 cm at 3 m/s. Video is 4:2:0, so 2–6 px objects lose chroma (S §2).
- Small missed thermal mines: the warm blob sits displaced on the box corner (noon:3, noon:4 #86–#90 at −1.0 to 0.0; afternoon:14; morning:6) (S §3.6).
- Persistent non-mine objects (S §3.7):
  - a pale angular body of about 9 cm (stone or marker), answered in 8 noon frames 5.5 AT sizes from a site;
  - a hole 8 AT sizes from noon:17, dark in visible and warm in thermal (4 answers);
  - two 5 cm pits one AT size from morning:2 (f0007 0.03, f0072 3.2).
  - E's F002/F061/F062 (f0007, f0072, f0073) is a dark speck 16–20 px below a found AT metal mine, with a hot streak; it is unresolved whether it is part of the mine (E §4.2d).
- Above-40 m frames (f0190–f0197) carry 13 of the 61 AT misses in 4 frames. The mines are streaks of about 12 × 5 px, the brightest objects of their frames, with best scores −2.3 to −12.7 (S §3.7). M130 −12.0, M135 −9.2, M136 −11.0, M137 −12.7 (E §2). In f0194 each of 4 missed mines has at most 5 unanswered non-box objects above it (P §2.4). f0164, f0191 and f0195 get no answer (E §2).
- Operator's own P(empty): f0164 0.52, f0191 and f0195 0.999; 2.6 frames empty in expectation (S §3.3). Sr §4: this reflects the plug-in at the μ mode.
- Mine-free composites, morning: 10 composites contain real unboxed mines and carry 106 of the 123 answers. f0058 has 39.9 mines fitted against 12.8 on the unaltered frame. Answers on unboxed mines are 42 in both rounds; on no mine 30 → 67 (E §1).
- Dome (morning:10): a smooth blue-grey sphere with a white highlight, in shadow, 25–28 misses, some at 13 px half-size (M018, M019, M051) (P §2.4, E §4.1b). In 15 of 28 missed views the object sits on the specular highlight (Mr g).
- White AP bodies at 5 m (f0160, f0166–f0168, f0198, f0217): saturated, not round, 9–14 px, missed at −0.1 to −5 (P §2.4).
- Border: 19 of 93 border boxes are missed, 13 of them AT. Half discs in f0003, f0021, f0026, f0030, f0042, f0044, f0064, f0112, f0121, f0172 (P §2.4). The level-set generator puts a component on 15 of 19 (E §4.1d).
- Literature (S §2):
  - in late spring, sunlit groundcover ends thermal detection of small warm bodies about 3 h after sunrise;
  - plastic bodies are cooler at sunrise and level with the ground by midday (Nikulin 2018);
  - a leaf is opaque at 8–14 µm;
  - May sun: below 33° for 3 h after sunrise and before sunset, 70° at noon (shadow 0.37 h);
  - at sun below 45° a flank gets 1.7–5.7 times the beam of a flat top.

## 3. Bugs or defects in the code of operators/final/model.py named by referees

None of E, S or P gives a line number.
- `hyper._moments` builds the Beta at the across-frame mean as its mode, not its mean (E §6.1). This is in hyper.py, not model.py.
- PARAMS carries a dead second component of the law of unanswered objects (log-normal ρ ≈ 0.20) (E §6.4).
- The ring statistic is computed with a reflected border, which turns a half disc into a lens (P §2.4, D3).
- Spacing law: P₁ is computed once (M via R §1). The anchor growth's six-pass limit hides period-2–4 cycles in 6 of 189 frames (f0031: P₁ 1.00, 0.98, 0.42, 1.00; also f0145, f0188, f0190, f0202, f0208) (Mr c).
- The model states c₁(w) and the operator computes min(w, 5) (M, cited by Er F3).
- A candidate reads the other sensor in its own band only (M; S and P via Sr §6, Pr §2).
- The thermal scalar's grey branch is never exercised in January (M §6, Sr §5).
- The frame-level fit sets its own scale. One strong object raises the fitted μ and admits weak ones (E §1). Under the 16-level display, clutter sets it: 61 confident answers in f0193/f0195/f0196, median score 3.4, 25 at 5 or more, median 272 px from any box, 42 of them scored −4 to −14 unaltered (E §8). The plug-in at the μ mode sends scores of "empty" frames to about −10 (M, Sr §4).
- R1 c's detail filter exists in the code but is not described in the report (E §11).

## 4. Constants

- All 40 kind-E constants reproduce exactly from the lab's chain on copies. Independent code reproduces the priors, the pattern law and the mean number of mines (E §7).
- Origin of each family (E §7):
  - reached by running the operator against the targets (34 of 40): tail shapes (8), priors of a, q and candidate level (8), object priors (4), spacing laws answered/missed (14);
  - law of ln cv (4): the operator's own anchors, supervised only by "every dev frame is a pattern";
  - mean number of mines (1): from the layout, no operator;
  - c (1): fixed point of the operator's fit, but of another configuration.
- M: 21 of 40 pass through the layout (Er F7; R §1).
- LOSO reproduces 91/68/151, +17 ± 8.3. The spacing laws alone give +9 ± 4.3 and are the only family that loses when held out (E §7).
- Search of the count:
  - E wrote "no constant was found by a search of the count" (E §9). Er F9 withdraws this in favour of M: the number of object-law passes was set by the count. The +19 ± 5.5 was on the superseded assembly; on the delivered operator it is +14 ± 7.8. 0/1/2/all passes give 92/142/164/170 answers on no box.
  - Er F9 endorses M's list of conventions that are not neutral: the pass, the censored share, the tail shapes, the prior of a pattern.
- Exponential prior shape: a convention, not an estimate. It was chosen on composites named in advance (Er F2 partial withdrawal).
- ε = 1/219 (rule of succession) is a property of how the set was assembled and should be filed as a convention (Mr f). It should be recorded before the run, with 0.1 and 0.5 as prices only (Er F2).
- Specific values:
  - c = 3.48 should be 2.96 (E §6.2);
  - tail shapes are from cache `base`; delivered thermal bands are 1.08/1.09 (E §6.3); ±0.06 lever, all at 1.00 or all at 1.10 gives 129 or 227 answers (R §1, M);
  - q priors: Beta(3.90, 1.30) has mean 0.750, not 0.906/0.926 (E §6.1).
- Priors of a: 56%/74% of their variance is sampling noise, with only 3 session units (0.112/0.063/0.079) (M via R §0.7). A cross-session width is a convention, kind C. The exponential marginal likelihood fits a between-frame deviation of 0.0000 in 2 of 3 sessions, where resampling gives 0.008 and 0.026 (Mr d).
- The third population was set at the January frequency 8·10⁻⁴ per mine and so changes nothing (S §3.1).
- Mean number of mines: half weight −7 ± 5.2, double +6 ± 6.0 (S §3.3).
- The gate and the exponential prior were chosen after measuring on dev-built test sets (E §9).

## 5. What the replies add

- **E reply**: accepts everything conceded and withdraws "chosen against a test count" in part. Points still standing or added:
  - the decision still let a population January lacks outweigh the few-mine composites and the 23 frames with at most 3 boxes;
  - asks for the morning mine-free answers split by unboxed mine vs no mine (30 → 67 vs 42) for every prior form;
  - ε at 1/219 should be recorded in advance;
  - Q1 conditions: named instrument and refusal size in a dated file before the run, and every instrument row reported for every statement;
  - the registration's covered-set exposure is the case S forecasts for May and must be in §9 with its size on the delivered operator. Q1 must re-measure figures taken on the assembly with the 5% test and R8;
  - restates finding 4 on S/P: "out of reach" holds for the half lost to unboxed mines, and "not out of reach" only for the rest (33 with more than 10 above);
  - unanswered: the morning:2 speck (F002/F061/F062), and the turnover of answers on no box (70 of 142 new; 53 of round 2's answered just below threshold);
  - Q6 d must state the refusal's reference (delivered law or no law). Against no law the delivered law may already fail; the count on clustered sets was not measured;
  - asks for a check script printing mode and mean of every prior from PARAMS, and for the 16-level row for f0193/f0195/f0196 under Q2 and Q3.
- **S reply**, new measurements (`S3r_similarity.py`, `S3r_anchors.py`):
  - registration correction 1a: the pooled scatter was nearly an identity because the sessions' slopes cancel. Per session: 2.95 → 2.76, 3.15 → 3.04, 2.61 → 2.54 px;
  - 1b: "not a warp" is withdrawn. S's slopes agree with M's in sign in 4 of 6 cells (noon −1.32%/−1.45% against M's −0.98%/−1.61%);
  - 1c: "nine AP at most" holds for one vector only;
  - new run with each session's scale term applied to the thermal image: 81/60/144 (noon AP 45). Opposite sign: 90/60/146 (noon AP 54). Misses −10 ± 2.8 (AP −9 ± 2.3), answers +2 ± 5.5, sum −8 ± 7.1; 13 boxes gained and 3 lost. "Spend nothing more" is withdrawn, and R §2.1 should be re-decided on this. **Contradiction**: M's reply withdraws the similarity on S's original bound (Mr fault 1), so the two replies cross;
  - flowers as anchors not confirmed. 69 extra answers at 10 per frame lie a median 1.0 spacing from the nearest flower, against 1.45 in the white run (38% vs 27% within 0.6–1.4). The new answers are marginal (median 0.6); 16 of 75 are on unboxed mines; AP misses fall by 10. The effect is mainly a frame-wide rise through the fitted number of mines;
  - caution: the implants are identical by construction. For Q9 (b), vary radius ±30%, chroma 40–100%, brightness 50–100%, a third half covered;
  - "at least one" (89/60/142) is the answer-level form only, and R's rejection is accepted. The camera order is now documented (Boson note), but "upper bound" stays an expectation until Q11;
  - "propose nothing for cold body" is superseded by M's two-band reading.
- **P reply**, new run (`P3r_ground_control.py`, 75 morning frames, 450 empty discs):
  - empty discs answered: untouched 0% (dome 22/50, 64 answers); half strength 10% (dome 42, 138 answers); full strength 72% (326/450, median +4.0 vs −6.4; dome 46; 485 answers);
  - "50 of 50" is withdrawn; "43 of 50 at 4–8%" stands with the 10% control. A 16% one-channel disc of the frame's own ground is answered as a mine 72% of the time;
  - "no more than three bodies look alike" (used by R Q9 for the group of five) is not P's fact and is wrong: groups of 4 olive AT bodies in every session, 5 AP-sized in the afternoon;
  - floor qualified by M: part of the frame effect is in the fit. 9 of P's 48 are in frames with at most 3 answers. Recompute after Q2/Q3, and add the floor of a calibrated score;
  - stands: the "out of reach" wording. Inside a session the bar is lawful (38/2,034) but does not transfer (31/160). Claim it only after Q2/Q3, as "out of reach for an operator that must also work in May";
  - the per-channel gain row should use gains fixed in advance (±8%, ±16%), in float and 8-bit;
  - the mask objection to D1 also applies to the lab's own disc implants and box covers.
- **M reply** (points relevant here):
  - withdraws the similarity; accepts the registration exception;
  - concedes E's +4.8 ± 4.5 and the clustered 62–69%;
  - adopts S/P's cut finding;
  - reports an unreported variant: band centring plus scale gives 60/91/244 (+102 ± 25.0);
  - the Q2 bar fails a true table 37% of the time (9 cells);
  - Q4's 16-level instrument has s.e. 43 and cannot refuse; name the noon dev answers instead (29 → 46);
  - the Q6 c fixed point cycles in 6 frames (87/60/154, +8 ± 4.1) and double-counts;
  - ε is a convention;
  - Q10's arc normalisation fixes variance, not the law;
  - the persistent single objects (about 15 of 35 answers on no site) have no statement in the model.

## 6. Predicted failures for the May test set

- Flowers and vivid numerous clutter (S §3.1, `S3_flowers_results.md`, `S3_flowers2_results.md`, 73 frames; control 31/17/47):

| flowers per frame | flowers answered | AP / AT missed | other answers on no box |
|---|---|---|---|
| 10 yellow | 730/730, median log-odds 13 (small AP mines 1.8) | 21/19 | 99 |
| 30 yellow | 1,773/2,190 | 56/47 | 98 (3 frames empty) |
| 100 yellow | 2/7,300 | 113/61 | 24 |

  - At 100, all 41 AP mines under 6 px are missed, and frames above 25 m lose their AT mines (1 → 29 of 54);
  - at 40% chroma: 515/730 answered and 83/30 at 100; at 20%: 103/730 and 44/24. White flowers do nothing;
  - cause: yellow lies along the frame's weakest colour direction, which whitening stretches;
  - unmown spring sward usually carries such things (forecast); litter, markers and yellowed leaves are the same case.
- White balance or per-channel gain (P §2.5): a gain no larger than a white-balance setting gives 86/73/144, morning AT 42 → 54. May's camera will not have January's white balance. A 16% one-channel ground step is answered as a mine 72% of the time (Pr §1.1).
- One strong object drags weak ones in: a May frame with a few visible mines among clutter is exactly the case (E §1). Clustered clutter defeats the spacing guard: P₁ > ½ in 62–69%, the 5% test passes in 45–55% (E §5). Under quantised or flat displays, clutter sets the frame's scale (E §8).
- Collapse to "no mines" wherever evidence is weaker than January's (S §3.3): above 25 m 15 → 21 misses, degraded renderings +20–38 AT, covered AT +91 ± 19.5, camera AT +27 ± 7.3 (E §2).
- Thermal display: sunlit May noon and afternoon will be in the equalised full-range regime January shows least, with bare soil and thatch 10–25 K above the canopy. A dewy morning will be gain-limited like January's, so the instrument's worst row overstates it (S §3.4).
- Thermal form by session (S §3.5 table):
  - morning: sun 10–33° from the east, light plastic crosses cold to warm within about 1 h, metal stays cold, mixed signs;
  - noon: sun 70°, no shadows, hot patchy background as hot as the mines;
  - afternoon: all warm.
  No January mine lacks a shadow; at a May noon none has one.
- Cover (S §3.7): in a 10–20 cm sward AP bodies (3–6 cm) lie under the canopy and AT bodies (8–13 cm) reach it. The visible sensor will be silent for small mines far more often, and most covered AP mines will have no box. The covered-set exposure of the registration (fitted to clutter, AT +14 ± 4.7) applies (Er F3).
- Annotators' bar: unknown and not transferable, so unboxed mines will again be charged as answers on no box (S §6; P §2.3).
- Empty frames: January has none in 217 (S §6). The mean of mines in view follows height (S §3.3).
- Registration's scale term differs per session and cannot be carried from January (Sr §1). The camera rendering may or may not be the first risk for May (S §4 change 3).
- Bodies: the 21 bodies are the one thing known in advance, but layouts do not carry over (P §2.1). Border share is the same, with four times as many frames (P D3).
