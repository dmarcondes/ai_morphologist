| 40:41 | $1.44$ = $1/\ln2$ | op/particles.py:56 `1.44**2/len(e)` | DERIVED: 1/ln 2 = 1.4427 (python) -> 1.44; the code uses 1.44 |
| 40:65 | $N_T$ 9225 = $(2\cdot15/2)^2\cdot41$ | op/temporal.py:178 `nt = (2*T_MAX/res)**2*(2*A_MAX+1)`; w/m_time.txt:2 "N_T=9225" | DERIVED: 15^2 x 41 = 9225 (python); equals m_time.txt:2 |
| 40:78 | Z_INC 1.645; one-sided $5\,\%$ | op/temporal.py:39 Z_INC = 1.645 | MATCH (value). DERIVED check: norm.ppf(0.95) = 1.6449 (python) |
| 40:91 | "as long as the band fraction is under $1/2$" | op/views.py:46 pair score = a+b-log10 f-log10(1+ab ln10); op/operator.py:138 minus log10(1/E_PAIR) | DERIVED: with a, b -> 0 the pair final is -log10 f - log10 2 >= 0 iff f <= 1/2 |
| 40:91 | "negative from $11$ bodies tested" | op/operator.py:145 sc = -log10(nt*Q_NEW/(E_NEW/2)) | DERIVED: nt=10 -> +0.035, nt=11 -> -0.0066 (python) |
| 40:91 | "if Q_NEW is raised by more than $35\,\%$" | same formula, nt=8 | DERIVED: zero at factor 1/0.73846 = 1.354, i.e. +35.4 % (python) |
| 50:5 | "$\NFA\le1/4$" (answered alone) | op/operator.py:126-128 final = score - log10(2/E_SINGLE), E_SINGLE = 0.5 | DERIVED: final >= 0 iff score >= log10 4 iff NFA <= 1/4 |
| 50:10 | "at most ten bodies tested" | op/operator.py:145 | DERIVED: score >= 0 iff nt <= 10 (nt=10: +0.035; 11: -0.007) |
| 50:13 | "non-negative only for $n_t\le10$" | as above | DERIVED |
| 50:13 | "about one view in seven" | 11/76 | DERIVED: 0.145 = 1/6.9 |
| 50:13 | "more than ten large bodies" | op/operator.py:145 | DERIVED (nt <= 10) |
| 50:18 | "$77\,n(s)$" | op/groups.py:56 `ns*len(radii)*len(ths)`, 7 radii x 11 thresholds | DERIVED: 7 x 11 = 77 |
| 50:20 | "exceeds $1/4$" | E_SINGLE as at 50:5 | DERIVED |
| 50:23 | "$77\,n(s)P_g$" | op/groups.py:51,56 | DERIVED (77) |
| 50:43 | "the radius needed is $1.4\mm$" | op/groups.py:14 RADII | DERIVED: smallest radius >= 1.11 mm in RADII is 1.4 |
| 50:43 | w31 "$\NFA$ between $1/4$ and $1$ in each view" | w/m_errors.txt:244-245 single finals -0.17, -0.29; w/m_time.txt:229-230 scores 0.43, 0.31 | DERIVED: NFA = 10^-0.43 = 0.37, 10^-0.31 = 0.49 |
| 50:46 | "$C\,(1-e^{-\delta^2/8})$" | Gaussian G1 integral (50:49) | DERIVED: C int_0^{d/2} rho e^{-rho^2/2} = C(1-e^{-d^2/8}) |
| 50:46 | "$0.3\mm$ ($4\px$)" | px 0.07 (w/data_overview.csv) | DERIVED: 0.3/0.07 = 4.29 px |
| 50:49 | "$0.90$ at $0.3\mm$" | formula, px 0.07 | DERIVED: 0.899 |
| 50:49 | "$0.64$ at $0.2\mm$" | | DERIVED: 0.640 |
| 50:49 | "$0.39$ at $0.14\mm$" | | DERIVED: 0.393 |
| 50:49 | "$0.23$ at $0.1\mm$" | | DERIVED: 0.225 |
| 50:49 | "a noise unit would be $0.19\,\sigma_0$" | robust scale of DoG(1,2) (op/detect.py:100-101) of white noise | DERIVED: sqrt(1/(4pi)+1/(16pi)-2/(10pi)) = 0.189 |
| 50:49 | "$C\ge1.1\,\sigma_0$" | 6 x 0.189 | DERIVED: 1.14 |
| 50:49 | "$C\ge2.0\,\sigma_0$" | 10.6 x 0.189 | DERIVED: 2.01 |
| 50:49 | "$\delta^{-3}$"; "eight times as dense" | | DERIVED: 2^3 = 8 |
| 50:52 | "at octave~1 ($0.7\mm$)" | op/detect.py:11 W_SE=5, f=2, px 0.07 | DERIVED: 5 x 2 x 0.07 = 0.70 |
| 50:52 | "about $6.3$ noise units per pixel" | G0 + b ln N with 50:55 values | DERIVED: 3 + 0.49 ln 780 = 6.263 (w/m_tissue_final.txt:28 median gmin over images 6.24) |
| 50:55 | "$7.2$ for the body to be answered alone" | | DERIVED: 3 + 0.49 (ln 780 + ln 7) = 7.22 |
| 50:55 | "$e=2.51\,\varsigma$" | | DERIVED: sqrt(2 pi) = 2.507 |
| 50:55 | "height needed is about $12$, $16.5$ and $20$" | 6.263 x e | DERIVED: with e = 1.85, 2.64, 3.18: 11.6, 16.5, 19.9 (with the rounded 1.9, 2.6, 3.2: 11.9, 16.3, 20.0) |
| 50:55 | "with a border of $5\px$ it is $31$" | 6.263 x 5 | DERIVED: 31.3 |
| 50:61 | "about one faint calcification in sixteen" | (325-304)/325 | DERIVED: 0.0646 = 1/15.5 |
| 50:64 | "($0.35$, $0.7$, $1.4$ and $2.8\mm$)" | 5 x 2^k x 0.07 | DERIVED |
| 50:67 | "Fourteen of the $1330$ strokes ... centre in the excluded parts" | w/m_field.txt:348-362 lists 14 strokes in (iii) skin band, (iv) border band or (v) d < 6 mm; :345 n = 1330 | DERIVED: count of the 14 listed rows (7 of them are only in (v), the zone d < 6 mm, not a grain exclusion) |
| 50:79 | "$65$ above $0.01$" | w/m_time.txt:86 (11 at or under 0.01) | DERIVED: 76 - 11 = 65 |
| 50:82 | "$\NFA\le1/4$"; "between $1/4$ and $1$" | as 50:5 | DERIVED |
| 50:95 | "about one woman without a target in six" | 3/19 | DERIVED: 0.158 = 1/6.3 |
| 50:98 | "less than $0.5\,\%$ of the breast" | op/temporal.py:340 pe = 2 min(pa, pb), ALPHA_E = 0.01 | DERIVED: P_B <= 0.005 |
| 50:98 | "less than $6.3\mmq$" | 0.005 x pi x 20^2 | DERIVED: 6.28 |
| 50:101 | "$\pi\sigma^2\le6.3\mmq$" | as 50:98 | DERIVED: 6.28 |
| 50:101 | "A prior calcification of $2.8\mm$ or more" | diameter 2 sqrt(6.28/pi) | DERIVED: 2.83 mm |
| 50:107 | "Three more ... the two of w38 ... and a second region inside a target of w25" | w/m_errors.txt:193, :198 (3 of 3 members at paint each), :178-179 (11 of 13 at paint; nearest target 0.0 mm, found by region [2]) | DERIVED: 2 + 1 = 3 regions with members at paint |
| 50:113 | "A disc of $4\mm$ holds $0.24$ of the $91$ faint objects" | pi 4^2 / 18800 x 91; 91 from w/minimal_group.txt:4 | DERIVED: 0.243 (0.241 with 90 others) |
| 50:116 | "$\NFA<1$"; "within $20\mm$"; "at most half of the zone" | op/groups.py:77; op/views.py:15; DERIVED as 40:91 | MATCH / DERIVED |
| 50:119 | "about four times as often as between women" | w/m_views.txt:99 own 0.0789, :94 exchanged 0.0185 per exam | DERIVED: 4.26 |
| 60:9 | "grows by a factor between $1.001$ and $1.07$" | w/m_time.txt:99 ratio old/new min 0.9324, max 0.9992 | DERIVED: 1/0.9992 = 1.0008, 1/0.9324 = 1.0725 |
| 60:13 | "one more woman ... two more answer regions" | 3-2, 16-14 | DERIVED |
| 70:7 | "above $5$ for the other nine" | w/m_errors.txt:18, 23, 30, 31, 33, 37, 39, 41, 44: 5.87, 10.56, 17.72, 10.48, 5.96, 8.03, 15.17, 19.19, 5.48 | DERIVED: 9 women, minimum 5.48 |
| 70:7 | "less than one half in four women" | the four values above under 0.5 | DERIVED |
| 70:42 | "in $11$ women" | w/eval_final.txt:1-15 (11 women with false regions > 0) | DERIVED: count 11 |
| 70:42 | "Nine are answered as single groups and seven through a pair" | w/m_errors.txt:120-196 rules (9 "single image alone", 7 "pair") | DERIVED |
| 70:42 | "For three I can name no cause" | 16 - 6 - 3 - 3 - 1 | DERIVED: 3 |
| 70:85 | "five are removed by a rule of time" | w/m_time.txt:181 (dismissed 2) + :210, :228, :232 (3) | DERIVED: 2 + 3 = 5 |
| 70:87 | "within one standard error" | w/m_cells.txt:132 away 0.49+-0.08 vs 0.53+-0.08 | DERIVED: difference 0.04 < 0.08 |
| 70:91 | "$8.6$ per image" | 1306/152 (not printed by m_paint; printed by w/m_errors.txt:204 8.59) | DERIVED: 8.59 |
| 70:91 | "$94\,\%$ above" | w/m_paint_final.txt:13-14 (118/128, 30/30) | DERIVED: 148/158 = 0.937 |
| CH:54 | "between 1.001 and 1.07" | w/m_time.txt:99 | DERIVED: 1.0008, 1.0725 |
| CH:88 | "One more woman ... two more answer regions" | 3-2, 16-14 | DERIVED |
