## 8. Where each idea came from

| idea | source |
|---|---|
| top-hat, flat operators, anamorphosis as a change of grey scale | Serra, *Image Analysis and Mathematical Morphology* (1982, 1988); Matheron's openings and granulometries behind them |
| noise equalisation of mammograms by the level-dependent noise | Karssemeijer (1993), known to me before the lab (the one idea taken from the detection literature); the physics of the level-dependent noise is in literature §4.4; the integral form Φ = ∫dg/σ is the variance-stabilising transformation |
| Proposition 2 (bounds of the top-hat) | my derivation |
| dynamics of maxima; stability | Grimaud (1992); Cohen-Steiner, Edelsbrunner, Harer (2007) |
| attribute openings; union-find by decreasing level | Breen and Jones (1996); Vincent's area opening (1993); Tarjan's union-find |
| diameter (Feret) opening and the length contrasts T_L; Propositions 4 and 5 | my construction, after seeing that the false detections of a first difference-of-Gaussians detector were beads on fibres |
| a-contrario detection, number of false alarms | Desolneux, Moisan, Morel (2000, 2008); for spots on textured backgrounds Grosjean and Moisan (2009) |
| exponential law of excesses | Pickands (1975); Adler (1981) for maxima of random fields |
| estimating the null on each image and cell by the median | mine; it is what "a-contrario against the image itself" requires |
| half-contrast resolution criterion | Rayleigh's and Sparrow's criteria, transposed to dynamics |
| absorption by detected hosts only | reading the miss of w08 MLO |
| size-class shift | the paint (table of §2.7); Mantel and Haenszel (1959) for the common odds ratio |
| groups in discs with binomial tails | Desolneux–Moisan–Morel's clusters; the lexicon for radii and the minimum of three (literature §1.3–1.4) |
| the local null and max(P_g, P_l) | mine, after the global null gave 94 false regions; Ripley's K for the over-dispersion measurement |
| nipple frame | radiological practice (distance from the nipple is how a lesion is reported in two views; literature §6) |
| stability by score | `PROBLEM.md`: "new or increasing calcifications are more suspicious than ones stable for years" |
| constellation rule and test of increase | the same sentence, and reading the false region of w30 (a triple present at the same relative places in the prior); the one-to-one condition from my own error |
| pairs of views, Fisher factor | a-contrario principle applied to two independent images; Fisher (1932) for the law of a product of p-values |
| member rule | mine; the convention of one expected false answer applied inside a group |
| the tiny-stroke control (displaced strokes) | mine |

No method was taken from the literature on computer-aided detection of microcalcifications beyond the noise equalisation; the review was read for the phenomenon (`reports/literature.md`).
