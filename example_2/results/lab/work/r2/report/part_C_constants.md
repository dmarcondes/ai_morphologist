## 5. Every constant, and where it comes from

Three kinds: **E** estimated from the dev data as a parameter of the model (script named); **G** fixed by the
geometry or resolution of the images; **C** a convention, with its measured sensitivity. No constant was set by
searching the count of errors. Sensitivities marked *r1* were measured on the round-1 operator (round-1 report,
`reports/variants_tables.md`); the others on the final one (`work/r2/pipe/sens.py`, `work/r2/tables/sens_SENSNAME.txt`,
given as AP missed / AT missed / answers on no box; the final operator has FINALTRIPLE).

| constant | value | kind | origin, and what changes if it changes |
|---|---|---|---|
| radii | 2·1.25^k, k = 0..12 | G, C | range: mine radii from 5 m to above 20 m; the step 1.25 is a convention (a rim is at most 12% off the nearest radius) |
| bands | 4 groups of 3–4 radii | C | clutter differs by size; not varied |
| σ_v | 1 px | G | resolution of the visible image; *r1*: 0.7 px +2, 1.4 px +45 errors |
| σ_t | 2 px | C | native thermal sample spacing (1.9 px); *r1*: 1 px −3, 3 px +1 |
| weight cap | 5 nats | C | Winsorisation; *r1*: cap 3 +29, cap 8 −19 errors (43 more mines, 24 more false answers); not moved |
| ring half-width | 0.75 px (thermal max(1, 0.15 r)) | C | *r1*: 0.5 px +5, 1.25 px −7 |
| thermal annulus | 1.3 r to 2 r | C | S §2.2: a surround beyond the halo (2.6–4 r) reads cold bodies better; built in C3, not adopted (§7) |
| quantiles of ℓ_r | 0.90, 0.99 | C | *r1*: 0.95, 0.995: −3 |
| peaks per band and statistic | 400; local maxima over 5×5 | C | *r1*: 250: +5 |
| reading window | r_b/3 px | C | registration error of a few px; C4 measured an explicit registration instead (§7) |
| grey test; palette scalar | channels within 4 levels; R + G + B·clip((G − 160)/60) | C | increasing along the palette; its unequal slope is an error of the model (§6.4) |
| tail of a list | top 30%, at least 40 values | C | SENS_TAILFRAC; SENS_TAILMIN |
| censored share of the tail | largest 30% | C | SENS_TAILKEEP |
| shortest list; tied tail | 5 values; fewer than max(5, 0.2m) distinct | C | guards for degenerate images (§6.4, constant thermal) |
| s_ref | 2 nats | C | level where the population law hands over to the list law; SENS_SREF |
| prior of a_V, a_Th | Gamma(9.06, 107.2), Gamma(1.29, 5.47) | E | law across dev frames of the per-frame maximum-likelihood value on the targets (`work/r2/pipe/hyper3.py`): a_V mean 0.084, sd 0.028; a_Th mean 0.236, sd 0.208. SENS_PRIOR |
| prior of q_V, q_Th | Beta(8.95, 1.02), Beta(1.92, 1.55) | E | same script: q_V mean 0.997; q_Th mean 0.63, sd 0.31 |
| mines in view | Gamma(5.39, 0.399) | E | mean 13.5, sd 5.8 sites in view per registered frame (`work/r2/tables/mines_in_view.txt`) |
| candidates per mine | 3.4 | E | answered candidates per answered object, pooled over dev frames, from the fit alone (`work/r2/pipe/cbar.py`). SENS_CBAR |
| band pseudo-count | 0.25 | C | Dirichlet prior on the shares of the bands; SENS_BAND |
| EM starts; stop | (0.3, 0.8, 0.01), (0.9, 0.5, 0.001); 10⁻⁴, 300 | C | both starts reach the same fixed point in all 217 frames (§4.7) |
| clips | a ∈ [0.001, 1], q ∈ [0.02, 0.999], π ≤ 0.3 | C | never active at the fixed points on dev except q_V at 0.999 |
| link level | L ≥ −2 | C | SENS_LINK |
| spacing: anchors needed; regularity | 4; cv < 0.5 | C | random points have cv 0.52; SENS_ANCH; SENS_CV |
| spacing law, answered | m 0.00, σ 0.12, η 0.10 | E | `work/r2/pipe/hyper_layout.py`: ln ρ of answered boxes to the nearest other anchor (n = 1,414) |
| spacing law, not answered | m −0.15, σ 0.27, η 0.015 | E | same, missed boxes (n = 195) |
| spacing: grid, bin, passes | 4 px, 0.1, 6 | C | numerical; passes: SENS_GROW |
| threshold | log-odds 0 | model | posterior ½; the triple along the threshold is in §6.2 |

The estimates of kind E use the boxes of the dev frames. They are parameters of an explicit model (a law of a_g
across frames, a law of a distance), eleven numbers in all, and §6.5 measures the operator with each of them
estimated on two sessions and applied to the third.
