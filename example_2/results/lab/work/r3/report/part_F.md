## 8. The errors

Every error of the final run is set against the physical mines of the repaired layout
(`work/r3/layout/account.py` → `work/r3/tables/account_final_r3.md`; groups: `error_groups_final_r3.txt`; named
views: `final_final_r3.txt` §7–9; places: `account_final_r3_offsite.txt`, `offsite_origin_final_r3.txt`).

### 8.1 Missed boxes (151), in disjoint groups

| group (in this order) | boxes | missed | round 2 |
|---|---|---|---|
| boxes on no mine (slips of the targets: f0014, f0044, f0048) | 3 | 3 | 3 |
| boxes touching the frame border | 93 | 19 | 20 |
| frames from above about 25 m (21 frames) | 163 | 21 | 15 |
| morning:10, AT metal dome | 41 | 25 | 25 |
| noon:15, AP metal, cold at noon | 26 | 13 | 14 |
| noon:1, AP plastic | 37 | 15 | 13 |
| morning:12, AP plastic | 15 | 10 | 10 |
| morning:6, AT plastic | 41 | 2 | 4 |
| other AP boxes below 4 px half-size | 28 | 15 | 12 |
| other AP boxes of 4–6 px | 98 | 16 | 19 |
| other AP boxes above 6 px | 164 | 9 | 13 |
| other AT boxes | 1,054 | 3 | 5 |

Thirty-three of the sixty sites are missed at least once; four of them carry 67 of the 127 misses that fall on a
site. Recall is 0.46 below 4 px half-size, 0.83 at 4–6 px, 0.91–1.00 above; 0.80 for boxes touching the border
against 0.92.

**(a) Morning:10 (28 missed views of 50; 27 in round 2).** A metal dome lit from the side, half in frost shadow:
its rim is not a closed contour in the frame's colour metric (median visible evidence 5.7 nats, thermal 1.0).
Three statements were built for it: the two-illuminant colours (R11) find four more of its views, with 36 more
answers on no box; the dome at the frame's scale (R9) finds four and costs more elsewhere; model R (R4) finds
four and fails under compression. **Cause named, three remedies measured, none adopted.**

**(b) Noon:15 (14 of 27).** A light metal AP body that reads cold at noon: visible evidence 7.7 nats, thermal
zero. With warm and cold as alternatives of one sensor 12 views are missed instead of 17, at +10 ± 6.5 morning
AT misses (R7 b).

**(c) Small plastic AP mines** (noon:1: 15 of 39, median half-size of the missed views 2.7 px; "other AP below
6 px": 31). The ring statistic at these radii tests "a compact strong dot" (§4.2), and a frame has hundreds. The
lightness extremum (R10) finds a third of them at 67 more answers on no box.

**(d) Morning:12 (10 of 15).** Plastic AP, 6.4 px, visible evidence 5.8 nats, no thermal reading; the
two-illuminant colours find all but one (R11).

**(e) From above 25 m (21; 15 in round 2).** Mostly AT plastic seen at 3–5 px (S, E). Round 3 made this group
worse, and the reason is the prior with its mode at zero (§4.8): in f0164, f0191 and f0195 nothing is
individually convincing and the operator answers nothing. Round 2 answered there by a floor that the mine-free
composites showed to be wrong. Of E's seven bright AP views M125 is now found; M120 and M121 stand at log-odds
−0.1 and −0.3 (visible evidence 10.9 and 10.5 nats, thermal zero); M117, M122, M126 and M137 lower. E's question
about the level-set generator of round 2 (`work/r3/tables/levelset_check_final_r3.txt`): it places a component
of at least one nat of persistence on LEVELSET_BORDER, and on M152 (4.5 nats, cold side). **So the remedy for
the border is "use the generator that exists", with a law for its persistence**; M152 itself is now found, and
13 of the 19 border misses are AT mines cut by the frame.

**(f) The pattern.** The spacing law removes 6 boxed mines that the sensors answer (round 2: 14) and admits 69
that they do not.

Against M's and E's tables of round 2: of the 153 boxes missed then, 25 are now found, and 23 found then are
missed now; the cause lists agree group by group (dome, cold disc, dots, border, height), and round 3 moved no
group by more than four boxes except (e), in the wrong direction.

### 8.2 Answers on a physical mine without a box (72)

64 fall on sites boxed in other frames and 8 on the two morning places that were never boxed (S). By site:
morning:16 17 answers, afternoon:16 12, noon:20 7, morning:18 6, morning:5 5 (the strongest thermal object of its
frames, unboxed five times). Detections of mines that count as errors: half of all answers on no box.

### 8.3 Answers on no site of the layout (66; round 2: 54), and 4 in unregistered frames

Of the 66, **35 fall on 11 places answered in two or more frames**; one object is answered at the same ground
position in eight noon frames, 5.5 AT sizes from the nearest site. The inventory has three mines the layout does
not hold (two morning, one noon); we cannot say that these places are those mines, and we count them as errors.
By session 19 / 21 / 26; noon had 12 in round 2. Of the 21 noon answers the sensors alone make 15, and round 2
had answered 4: its spacing law, applied through a gate that was no test, refused the others as off the
pattern. Now the pattern is probable in only 5 of their frames, and the law refuses in proportion
(Proposition 9). Eleven answers on no box lie within 12 px of the frame border, four of them on mines without a
box; round 2 had twelve.

**The person of f0043** (the most confident false answer of round 2) is answered again: sensor log-odds +12.8,
final +9.7. Under the test at 5% the law refused it (−17.2); with P₁ = 0.955 in that frame the law may take at
most ln(1 − P₁) = 3.1 nats. S's third population (a foreign body, 8·10⁻⁴ per mine) would take 2.6 more and not
change the answer. Nothing in the model lowers the evidence of an object unlike January's clutter.

## 9. What to expect in May

**Estimated in each frame**, and so expected to carry over: the colour metric; the surprise of an edge; the
thermal offset; the law of each list of peaks and of the frame's objects; the weight of each sensor (a, q),
within what the priors allow; the unit of the pattern, and how probable a pattern is.

**January numbers in the operator**: forty (§5). With one session left out they cost LOSO_COST (§6.5).

**The annotation.** The operator estimates the probability of a mine; the score counts boxes. In January half of
the answers on no box at the model's threshold are mines without a box. If May is annotated as January's
morning was, that share will be higher (S); whether May's boxes were drawn on the thermal image we do not know.
§6.2 gives the triple along the threshold; we build in no shift.

**The thermal image.** S's forecast is that May's contrasts are weaker and of mixed sign at an unknown hour. The
thermal statistic is two-sided and its weight is fitted per frame, down to silence. A thermal-only mine is
answered at half rate at IMPL_HALF clutter standard deviations; a camera that equalises its display costs up to
CAM_COST AT mines in a frosty morning and almost nothing later in the day; a quantised display produces false
answers (§6.4).

**The visible image.** Taller green grass covers part of each mine: with a quarter of each box covered AP recall
falls from COVER_AP0 to COVER_AP25 and AT recall from COVER_AT0 to COVER_AT25. Compression and clipping remain an
exposure (JPEG at quality 40: JPEG_ROW).

**Weak or few mines.** Where the mines of a frame show weakly, or are one to three, the operator finds fewer of
them than round 2 did, and above about 40 m it may answer nothing (§6.4, §8.1 e). On composites without boxed
mines it gives 0.67 answers per frame, 0.38 on no mine.

**The pattern.** If May's mines are not laid regularly, P₁ falls and the operator approaches the sensors-only
one: with the dev anchors moved to random places it gives 122 / 99 / 123 against 116 / 98 / 114 without the law.
If they are laid in another regular pattern the unit d₀ adapts and the laws, which are dimensionless, are
January's (anchors sheared and staggered: 103 / 87 / 138).

## 10. Where each number comes from

| section | scripts | outputs (`work/r3/tables/` unless said) |
|---|---|---|
| operator, port, time | `operators/final/`; `work/r3/final/port_check.py`, `op_check.py` | `op_check_final_r3.txt` |
| §2 | `work/r3/layout/` | `mines_in_view_repaired.txt`, `visibility_repaired.md` |
| §4 | `work/r3/stats/modelR_fit.py`; `final/registration_eval.py`, `modes.py`; `tailshape.py`; `calib.py` | `modelR_results.md`, `registration_final_r3.txt`, `modes_final_r3.txt`, `tailshape_base.txt`, `calib_final5.txt`, `passes_final3.txt` |
| §5 | `work/r3/chain.py`, `hyper.py`, `sens.py` | `chain_pl_founder.txt`, `sens_final5.txt` |
| §6.1–6.3 | `final/final_run.py`, `final_tables.py`, `boot_sites.py`; `lab.py cmp` | `final_final_r3.txt`, `cmp_r2_final_r2__final_r3.txt`, `boot_sites_*.txt` |
| §6.4 | `work/r2/tests/run_tests.py`; `work/r3/tests/run_instruments.py`; `r3_composites.py`; `final/harness_pairs.py`, `ladder_instr.py` | `work/r2/tables/tests_final_r3.md`; `instr_final_r3_*.md`, `instr_final_r2_*.md`, `harness_pairs_final_r3.txt`, `r3_composites_final5.txt`, `ladder_instr_*.txt` |
| §6.5 | `loso.py`; `final/loso_parts.py`, `loso_r2.py` | `loso_final5.txt`, `loso_final5_pairs.txt`, `loso_parts_final5.txt` |
| §7 | `ladder.py`, `quick.py`, `r6.py`; `final/gate_tests.py`, `cfg_on_sets.py`, `remeasure.py`; `work/r3/stats/` | `ladder_inf.txt`, `r6_final3.txt`, `gate_tests_*.txt`, `cfg_on_sets_*.txt`, `remeasure_final.txt`, `*_results.md`, `cmp_*.txt` |
| §8 | `work/r3/layout/account.py`; `final/error_groups.py`, `offsite.py`, `levelset_check.py` | `account_final_r3.*`, `error_groups_final_r3.txt`, `levelset_check_final_r3.txt` |

The run `final5` (the staging pipeline `work/r3/model.py` on cached candidate tables) and the run `final_r3` (the
delivered file on the images) give the same answers on all 217 frames. Two earlier assemblies of this round are
kept in `work/r3/final/superseded/`: `test5` (the test at 5% and R8; tables `final3`, `r3_test5`), on which
R4–R11 were re-measured, and `visible` (the probability of a pattern with R8; tables `final4`, `r3_visible`).
Neither change touches the statistics.

**Where the ideas came from.** The noise of a count difference, the two-level reliability table, model R, the
consistent unit, the mirror test, the three-way thermal likelihood: referee M. The test that is a test, anchors
without a pattern, composites with the prior at half and double weight, the clipping mechanism: referee E.
Implants, partial cover, the dome at the frame's scale, the conjunction for the two illuminants: referee P. The
defective sites, the camera rendering, the thermal sign, the third population, the heights: referee S. Ours: the
object law with its pass, the exponential prior, the labelled tail shapes, the probability of a pattern, the
main group and the two-component spacing law by border class, the registration by the visible answers.

## 11. Unfinished work

1. **A law for the persistence of level-set components**, so that mines cut by the border and non-circular
   bodies get candidates (§8.1 e).
2. **A cold reading that does not tax warm mines** (§8.1 b): the rim term must be signed and conditional on the
   state.
3. **The metal dome in two illuminants** (§8.1 a): three remedies, each with its own evidence and its own harm.
4. **Few or weak mines**: the operator can now say "no mines" where there are some, and under a degraded thermal
   image this costs AT mines (§6.4).
5. **The thermal rendering**: the statistic depends on the display; quantised displays produce false answers.
6. **Outliers in the colour metric** (R5): clipping and compression.
7. **The afternoon and the spacing law**: a net loss of 7 ± 2.2 there.
8. **Objects unlike January's clutter** (the person of f0043) and **persistent objects off the pattern** (§8.3).
9. **The candidate level is not calibrated** (§4.7); the object law hides it and does not repair it.
