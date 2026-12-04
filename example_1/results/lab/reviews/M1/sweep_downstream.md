# Reviewer M, round 1: one-at-a-time sensitivity of the final operator to its constants downstream of the grain detector

Grain tables from /tmp/reviewM/cache (delivered detect.py); each configuration = copy of operators/final with ONE constant
edited in the source text (E_SINGLE, E_PAIR: one pair edited together); harness reviews/M1/harness.py --procs 3.
Scripts: reviews/M1/sweep_make.py (copies, edits, diff check), sweep_run.sh (runs), sweep_table.py (this table).
Counts as in PROBLEM.md on the 38 women (39 target regions on the recent images).

Base: details `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

Base false regions: w02:MLO@(406,485) f=3.12, w09:CC@(1807,1469) f=1.81, w10:MLO@(714,2451) f=0.08, w12:CC@(3320,2846) f=0.74, w14:MLO@(2386,1298) f=0.50, w17:MLO@(2994,1627) f=0.15, w18:MLO@(1597,2055) f=0.48, w21:MLO@(3061,1313) f=0.83, w23:MLO@(2596,940) f=1.62, w28:CC@(2186,100) f=0.44, w31:MLO@(668,2477) f=3.00, w34:CC@(1768,1646) f=3.62, w34:CC@(2069,1566) f=2.80, w34:CC@(2877,1635) f=4.18, w38:CC@(1859,2891) f=0.66

## Counts

| constant | value | regions missed | false regions | women missed | false women | regions on priors |
|---|---|---|---|---|---|---|
| (base) | - | 4 | 15 | 0 (-) | 3 (w10 w12 w38) | 34 |
| particles.DELTA_COARSE | 0.0 | 5 | 15 | 1 (w09) | 4 (w05 w10 w12 w38) | 30 |
| particles.DELTA_COARSE | 2.0 | 4 | 15 | 0 (-) | 3 (w10 w12 w38) | 34 |
| particles.DELTA_COARSE | 2.77 | 4 | 15 | 0 (-) | 3 (w10 w12 w38) | 34 |
| particles.DELTA_COARSE | 3.81 | 4 | 15 | 0 (-) | 3 (w10 w12 w38) | 34 |
| particles.DELTA_COARSE | 4.5 | 4 | 16 | 0 (-) | 3 (w10 w12 w38) | 33 |
| temporal.SD_S | 7.2 | 4 | 15 | 0 (-) | 3 (w10 w12 w38) | 34 |
| temporal.SD_S | 11.9 | 4 | 15 | 0 (-) | 3 (w10 w12 w38) | 34 |
| temporal.SD_S | 13.5 | 5 | 15 | 0 (-) | 3 (w10 w12 w38) | 34 |
| particles.T0 | 3.5 | 5 | 13 | 1 (w18) | 3 (w12 w36 w38) | 30 |
| particles.T0 | 4.5 | 3 | 20 | 0 (-) | 4 (w10 w12 w20 w38) | 31 |
| operator.D_ZONE | 4.0 | 4 | 17 | 0 (-) | 4 (w10 w12 w16 w38) | 32 |
| operator.D_ZONE | 8.0 | 4 | 15 | 0 (-) | 3 (w10 w12 w38) | 32 |
| groups.RLOC | 15.0 | 9 | 12 | 1 (w03) | 2 (w12 w38) | 24 |
| groups.RLOC | 30.0 | 4 | 24 | 0 (-) | 7 (w10 w12 w13 w30 w36 w37 w38) | 40 |
| groups.RADII | (2.0, 2.8, 4.0, 5.6, 8.0) | 5 | 14 | 0 (-) | 3 (w10 w36 w38) | 34 |
| groups.RADII | (1.0, 1.4, 2.0, 2.8, 4.0, 5.6, 8.0, 11.3) | 4 | 14 | 0 (-) | 3 (w10 w12 w38) | 35 |
| groups.RADII | (1.0, 2.0, 4.0, 8.0) | 6 | 16 | 0 (-) | 4 (w10 w12 w36 w38) | 32 |
| groups.THS | tuple(-3.0+1.0*j for j in range(16)) | 5 | 13 | 0 (-) | 3 (w12 w36 w38) | 33 |
| groups.THS | tuple(-3.0+1.5*j for j in range(7)) | 4 | 17 | 0 (-) | 4 (w10 w12 w36 w38) | 38 |
| groups.THS | tuple(-3.0+3.0*j for j in range(6)) | 5 | 17 | 0 (-) | 4 (w10 w12 w36 w38) | 30 |
| groups.KMIN | 4 | 10 | 10 | 0 (-) | 1 (w10) | 27 |
| groups.KMIN | 5 | 14 | 10 | 3 (w01 w08 w18) | 1 (w10) | 20 |
| groups.SUP | 10.0 | 4 | 19 | 0 (-) | 3 (w10 w12 w38) | 34 |
| groups.SUP | 20.0 | 4 | 15 | 0 (-) | 3 (w10 w12 w38) | 33 |
| groups.CLEAR | 5.0 | 4 | 15 | 0 (-) | 3 (w10 w12 w38) | 34 |
| groups.CLEAR | 15.0 | 4 | 16 | 0 (-) | 3 (w10 w12 w38) | 34 |
| temporal.TOL_T | 10.0 | 4 | 16 | 0 (-) | 3 (w10 w12 w38) | 34 |
| temporal.TOL_T | 20.0 | 5 | 15 | 0 (-) | 3 (w10 w12 w38) | 34 |
| temporal.RHO | 2.0 | 4 | 16 | 0 (-) | 3 (w10 w12 w38) | 34 |
| particles.RAD_MERGE | 6.0 | 7 | 12 | 0 (-) | 3 (w12 w13 w38) | 31 |
| views.TOL_V | 10.0 | 4 | 14 | 0 (-) | 3 (w10 w12 w38) | 32 |
| views.TOL_V | 30.0 | 4 | 16 | 0 (-) | 3 (w10 w12 w38) | 34 |
| operator.E_SINGLE, E_PAIR | 0.9, 0.1 | 4 | 16 | 0 (-) | 4 (w10 w12 w36 w38) | 35 |
| operator.E_SINGLE, E_PAIR | 0.1, 0.9 | 6 | 9 | 1 (w18) | 1 (w12) | 26 |

## Differences from the base

Targets: woman:view#k (k = connected component of the target mask). False regions: woman:view@(cy,cx px) f = final score;
a false region of a configuration is "the same" as a base one when on the same image within 5.0 mm.

**particles.DELTA_COARSE = 0.0** (`DELTA_COARSE = 0.0`)
- targets newly missed: w09:MLO#1
- targets newly found: -
- false regions gained: w05:CC@(1753,1254) f=0.00, w21:CC@(2551,1389) f=0.71, w25:CC@(2112,1230) f=3.04
- false regions lost: w09:CC@(1807,1469) f=1.81, w14:MLO@(2386,1298) f=0.50, w34:CC@(2069,1566) f=2.80
- women missed: +[w09] -[-]; false women: +[w05] -[-]; regions on priors 34 -> 30
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w05:CC_:FALSE1 w09:CC_:MISS1 w09:MLO:MISS1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:CC_:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:CC_:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE2 w38:CC_:FALSE1`

**particles.DELTA_COARSE = 2.0** (`DELTA_COARSE = 2.0`): identical errors to the base (same details, same false-region locations)

**particles.DELTA_COARSE = 2.77** (`DELTA_COARSE = 2.77`): identical errors to the base (same details, same false-region locations)

**particles.DELTA_COARSE = 3.81** (`DELTA_COARSE = 3.81`): identical errors to the base (same details, same false-region locations)

**particles.DELTA_COARSE = 4.5** (`DELTA_COARSE = 4.5`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w25:MLO@(1326,1172) f=12.21
- false regions lost: -
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 33
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**temporal.SD_S = 7.2** (`SD_S = 7.2`): identical errors to the base (same details, same false-region locations)

**temporal.SD_S = 11.9** (`SD_S = 11.9`): identical errors to the base (same details, same false-region locations)

**temporal.SD_S = 13.5** (`SD_S = 13.5`)
- targets newly missed: w09:MLO#1
- targets newly found: -
- false regions gained: -
- false regions lost: -
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 34
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w09:MLO:MISS1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**particles.T0 = 3.5** (`T0 = 3.5`)
- targets newly missed: w18:MLO#1
- targets newly found: -
- false regions gained: w11:MLO@(1498,1360) f=2.14, w14:MLO@(2759,1058) f=0.59, w25:MLO@(2534,1151) f=12.77, w36:MLO@(2468,445) f=0.27
- false regions lost: w09:CC@(1807,1469) f=1.81, w10:MLO@(714,2451) f=0.08, w17:MLO@(2994,1627) f=0.15, w18:MLO@(1597,2055) f=0.48, w34:CC@(1768,1646) f=3.62, w34:CC@(2069,1566) f=2.80
- women missed: +[w18] -[-]; false women: +[w36] -[w10]; regions on priors 34 -> 30
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w11:MLO:MISS1 w11:MLO:FALSE1 w12:CC_:FALSE1 w14:MLO:FALSE2 w18:CC_:MISS1 w18:MLO:MISS1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE1 w36:MLO:FALSE1 w38:CC_:FALSE1`

**particles.T0 = 4.5** (`T0 = 4.5`)
- targets newly missed: -
- targets newly found: w18:CC#1
- false regions gained: w11:MLO@(1491,1356) f=2.83, w14:MLO@(3197,218) f=12.06, w20:MLO@(3323,1870) f=0.03, w25:CC@(2112,1230) f=4.44, w25:MLO@(2534,1151) f=14.72, w27:CC@(1866,2062) f=0.52, w38:CC@(2154,2359) f=0.03
- false regions lost: w18:MLO@(1597,2055) f=0.48, w34:CC@(1768,1646) f=3.62
- women missed: +[-] -[-]; false women: +[w20] -[-]; regions on priors 34 -> 31
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w11:MLO:FALSE1 w12:CC_:FALSE1 w14:MLO:FALSE2 w17:MLO:FALSE1 w20:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:CC_:FALSE1 w25:MLO:FALSE1 w27:CC_:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE2 w38:CC_:FALSE2`

**operator.D_ZONE = 4.0** (`D_ZONE = 4.0`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w11:MLO@(1515,1381) f=2.87, w16:CC@(3654,3281) f=0.97
- false regions lost: -
- women missed: +[-] -[-]; false women: +[w16] -[-]; regions on priors 34 -> 32
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w11:MLO:FALSE1 w12:CC_:FALSE1 w14:MLO:FALSE1 w16:CC_:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**operator.D_ZONE = 8.0** (`D_ZONE = 8.0`): identical errors to the base (same details, same false-region locations)

**groups.RLOC = 15.0** (`RLOC = 15.0`)
- targets newly missed: w02:CC#1, w03:CC#1, w09:MLO#1, w31:CC#1, w31:MLO#1
- targets newly found: -
- false regions gained: w25:CC@(2112,1230) f=2.11
- false regions lost: w10:MLO@(714,2451) f=0.08, w14:MLO@(2386,1298) f=0.50, w17:MLO@(2994,1627) f=0.15, w28:CC@(2186,100) f=0.44
- women missed: +[w03] -[-]; false women: +[-] -[w10]; regions on priors 34 -> 24
- details: `w02:CC_:MISS1 w02:MLO:FALSE1 w03:CC_:MISS1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w09:MLO:MISS1 w11:MLO:MISS1 w12:CC_:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:CC_:FALSE1 w31:CC_:MISS1 w31:MLO:MISS1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**groups.RLOC = 30.0** (`RLOC = 30.0`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w13:CC@(3090,78) f=0.14, w15:MLO@(2119,3267) f=0.28, w23:CC@(2451,1169) f=0.77, w25:MLO@(1326,1172) f=13.79, w25:MLO@(2526,1156) f=15.56, w30:MLO@(2580,800) f=0.03, w36:CC@(2296,805) f=0.21, w37:MLO@(2029,2367) f=0.49, w38:CC@(3066,3026) f=0.18
- false regions lost: -
- women missed: +[-] -[-]; false women: +[w13 w30 w36 w37] -[-]; regions on priors 34 -> 40
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w13:CC_:FALSE1 w14:MLO:FALSE1 w15:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:CC_:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE2 w28:CC_:FALSE1 w30:MLO:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w36:CC_:FALSE1 w37:MLO:FALSE1 w38:CC_:FALSE2`

**groups.RADII = (2.0, 2.8, 4.0, 5.6, 8.0)** (`RADII = (2.0, 2.8, 4.0, 5.6, 8.0)`)
- targets newly missed: w08:MLO#1
- targets newly found: -
- false regions gained: w36:MLO@(2468,445) f=0.05
- false regions lost: w12:CC@(3320,2846) f=0.74, w21:MLO@(3061,1313) f=0.83
- women missed: +[-] -[-]; false women: +[w36] -[w12]; regions on priors 34 -> 34
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w08:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w36:MLO:FALSE1 w38:CC_:FALSE1`

**groups.RADII = (1.0, 1.4, 2.0, 2.8, 4.0, 5.6, 8.0, 11.3)** (`RADII = (1.0, 1.4, 2.0, 2.8, 4.0, 5.6, 8.0, 11.3)`)
- targets newly missed: -
- targets newly found: -
- false regions gained: -
- false regions lost: w17:MLO@(2994,1627) f=0.15
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 35
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**groups.RADII = (1.0, 2.0, 4.0, 8.0)** (`RADII = (1.0, 2.0, 4.0, 8.0)`)
- targets newly missed: w09:MLO#1, w18:MLO#1
- targets newly found: -
- false regions gained: w36:MLO@(2468,445) f=0.15
- false regions lost: -
- women missed: +[-] -[-]; false women: +[w36] -[-]; regions on priors 34 -> 32
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w09:MLO:MISS1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w36:MLO:FALSE1 w38:CC_:FALSE1`

**groups.THS = tuple(-3.0+1.0*j for j in range(16))** (`THS = tuple(-3.0+1.0*j for j in range(16))`)
- targets newly missed: w09:MLO#1
- targets newly found: -
- false regions gained: w36:MLO@(2468,445) f=0.54
- false regions lost: w10:MLO@(714,2451) f=0.08, w14:MLO@(2386,1298) f=0.50, w17:MLO@(2994,1627) f=0.15
- women missed: +[-] -[-]; false women: +[w36] -[w10]; regions on priors 34 -> 33
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w09:MLO:MISS1 w11:MLO:MISS1 w12:CC_:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w36:MLO:FALSE1 w38:CC_:FALSE1`

**groups.THS = tuple(-3.0+1.5*j for j in range(7))** (`THS = tuple(-3.0+1.5*j for j in range(7))`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w25:MLO@(1326,1172) f=12.36, w36:MLO@(2468,445) f=0.10
- false regions lost: -
- women missed: +[-] -[-]; false women: +[w36] -[-]; regions on priors 34 -> 38
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w36:MLO:FALSE1 w38:CC_:FALSE1`

**groups.THS = tuple(-3.0+3.0*j for j in range(6))** (`THS = tuple(-3.0+3.0*j for j in range(6))`)
- targets newly missed: w18:MLO#1
- targets newly found: -
- false regions gained: w14:MLO@(2759,1058) f=0.74, w25:MLO@(1326,1172) f=12.02, w36:MLO@(2468,445) f=0.17
- false regions lost: w14:MLO@(2386,1298) f=0.50
- women missed: +[-] -[-]; false women: +[w36] -[-]; regions on priors 34 -> 30
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w36:MLO:FALSE1 w38:CC_:FALSE1`

**groups.KMIN = 4** (`KMIN = 4`)
- targets newly missed: w01:MLO#1, w08:MLO#1, w09:MLO#1, w27:MLO#1, w31:CC#1, w31:MLO#1
- targets newly found: -
- false regions gained: -
- false regions lost: w12:CC@(3320,2846) f=0.74, w18:MLO@(1597,2055) f=0.48, w21:MLO@(3061,1313) f=0.83, w34:CC@(1768,1646) f=3.62, w38:CC@(1859,2891) f=0.66
- women missed: +[-] -[-]; false women: +[-] -[w12 w38]; regions on priors 34 -> 27
- details: `w01:MLO:MISS1 w02:MLO:FALSE1 w03:MLO:MISS1 w08:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w09:MLO:MISS1 w10:MLO:FALSE1 w11:MLO:MISS1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w23:MLO:FALSE1 w27:MLO:MISS1 w28:CC_:FALSE1 w31:CC_:MISS1 w31:MLO:MISS1 w31:MLO:FALSE1 w34:CC_:FALSE2`

**groups.KMIN = 5** (`KMIN = 5`)
- targets newly missed: w01:CC#1, w01:MLO#1, w08:CC#1, w08:MLO#1, w09:MLO#1, w18:MLO#1, w27:MLO#1, w31:CC#1, w31:MLO#1, w34:MLO#1
- targets newly found: -
- false regions gained: w25:MLO@(2526,1156) f=13.41
- false regions lost: w12:CC@(3320,2846) f=0.74, w18:MLO@(1597,2055) f=0.48, w21:MLO@(3061,1313) f=0.83, w34:CC@(1768,1646) f=3.62, w34:CC@(2069,1566) f=2.80, w38:CC@(1859,2891) f=0.66
- women missed: +[w01 w08 w18] -[-]; false women: +[-] -[w12 w38]; regions on priors 34 -> 20
- details: `w01:CC_:MISS1 w01:MLO:MISS1 w02:MLO:FALSE1 w03:MLO:MISS1 w08:CC_:MISS1 w08:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w09:MLO:MISS1 w10:MLO:FALSE1 w11:MLO:MISS1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:MISS1 w23:MLO:FALSE1 w25:MLO:FALSE1 w27:MLO:MISS1 w28:CC_:FALSE1 w31:CC_:MISS1 w31:MLO:MISS1 w31:MLO:FALSE1 w34:CC_:FALSE1 w34:MLO:MISS1`

**groups.SUP = 10.0** (`SUP = 10.0; CLEAR = 10.0`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w02:MLO@(194,488) f=0.02, w17:CC@(1705,1502) f=3.63, w19:MLO@(1229,3086) f=3.24, w25:MLO@(2534,1151) f=13.46
- false regions lost: -
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 34
- details: `w02:MLO:FALSE2 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:CC_:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w19:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**groups.SUP = 20.0** (`SUP = 20.0; CLEAR = 10.0`): identical errors to the base (same details, same false-region locations)

**groups.CLEAR = 5.0** (`SUP = 15.0; CLEAR = 5.0`): identical errors to the base (same details, same false-region locations)

**groups.CLEAR = 15.0** (`SUP = 15.0; CLEAR = 15.0`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w25:CC@(2112,1230) f=3.20
- false regions lost: -
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 34
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:CC_:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**temporal.TOL_T = 10.0** (`TOL_T = 10.0`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w14:MLO@(2759,1058) f=0.59
- false regions lost: -
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 34
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE2 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**temporal.TOL_T = 20.0** (`TOL_T = 20.0`)
- targets newly missed: w17:MLO#1
- targets newly found: -
- false regions gained: -
- false regions lost: -
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 34
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:MISS1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**temporal.RHO = 2.0** (`RHO = 2.0`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w38:CC@(1702,2396) f=0.07
- false regions lost: -
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 34
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE2`

**particles.RAD_MERGE = 6.0** (`RAD_MERGE = 6.0`)
- targets newly missed: w01:MLO#1, w09:MLO#1, w18:MLO#1
- targets newly found: -
- false regions gained: w13:CC@(3095,88) f=0.26
- false regions lost: w10:MLO@(714,2451) f=0.08, w17:MLO@(2994,1627) f=0.15, w21:MLO@(3061,1313) f=0.83, w34:CC@(1768,1646) f=3.62
- women missed: +[-] -[-]; false women: +[w13] -[w10]; regions on priors 34 -> 31
- details: `w01:MLO:MISS1 w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w09:MLO:MISS1 w11:MLO:MISS1 w12:CC_:FALSE1 w13:CC_:FALSE1 w14:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:MISS1 w18:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE2 w38:CC_:FALSE1`

**views.TOL_V = 10.0** (`TOL_V = 10.0`)
- targets newly missed: -
- targets newly found: -
- false regions gained: -
- false regions lost: w34:CC@(2069,1566) f=2.80
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 32
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE2 w38:CC_:FALSE1`

**views.TOL_V = 30.0** (`TOL_V = 30.0`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w15:CC@(2155,2738) f=6.46
- false regions lost: -
- women missed: +[-] -[-]; false women: +[-] -[-]; regions on priors 34 -> 34
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w15:CC_:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1`

**operator.E_SINGLE, E_PAIR = 0.9, 0.1** (`E_SINGLE = 0.9 / E_PAIR = 0.1`)
- targets newly missed: -
- targets newly found: -
- false regions gained: w36:MLO@(2468,445) f=0.16
- false regions lost: -
- women missed: +[-] -[-]; false women: +[w36] -[-]; regions on priors 34 -> 35
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w36:MLO:FALSE1 w38:CC_:FALSE1`

**operator.E_SINGLE, E_PAIR = 0.1, 0.9** (`E_SINGLE = 0.1 / E_PAIR = 0.9`)
- targets newly missed: w09:MLO#1, w18:MLO#1
- targets newly found: -
- false regions gained: -
- false regions lost: w10:MLO@(714,2451) f=0.08, w14:MLO@(2386,1298) f=0.50, w17:MLO@(2994,1627) f=0.15, w18:MLO@(1597,2055) f=0.48, w28:CC@(2186,100) f=0.44, w38:CC@(1859,2891) f=0.66
- women missed: +[w18] -[-]; false women: +[-] -[w10 w38]; regions on priors 34 -> 26
- details: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w09:MLO:MISS1 w11:MLO:MISS1 w12:CC_:FALSE1 w18:CC_:MISS1 w18:MLO:MISS1 w21:MLO:FALSE1 w23:MLO:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3`

## Summary (34 configurations, all ran, no crash)

1. Women missed changes (base 0) for 5 of 13 constants: DELTA_COARSE=0.0 (w09), T0=3.5 (w18), RLOC=15 (w03), KMIN=5 (w01 w08 w18), (E_SINGLE,E_PAIR)=(0.1,0.9) (w18).
2. The false-women count changes (base 3: w10 w12 w38) for 9 constants: DELTA_COARSE=0.0 (4), T0=4.5 (4), D_ZONE=4 (4), RLOC=15 (2), RLOC=30 (7), RADII=(1,2,4,8) (4), THS step 1.5 to 6 and step 3 (4 each), KMIN=4 and 5 (1 each), E=(0.9,0.1) (4), E=(0.1,0.9) (1).
3. The count stays at 3 but the set of false women changes for T0=3.5 (w12 w36 w38), RADII without 1.0/1.4 (w10 w36 w38), THS step 1.0 (w12 w36 w38), RAD_MERGE=6 (w12 w13 w38).
4. w36 becomes a false woman in 8 configurations (T0=3.5, RLOC=30, RADII a and c, THS a, b, c, E=(0.9,0.1)); w10 stops being one in 5 (T0=3.5, RLOC=15, THS step 1.0, RAD_MERGE=6, E=(0.1,0.9)); w12 and w38 each stop in 3 (both at KMIN=4 and KMIN=5; w12 also at RADII without 1.0/1.4, w38 also at E=(0.1,0.9)).
5. Both women counts and both sets stay as in the base for: DELTA_COARSE 2.0-4.5, SD_S 7.2-13.5, D_ZONE=8, RADII with 11.3 added, SUP 10/20, CLEAR 5/15, TOL_T 10/20, RHO=2, TOL_V 10/30.
6. Errors identical to the base (same details, same false-region locations) for: DELTA_COARSE 2.0, 2.77, 3.81; SD_S 7.2, 11.9; D_ZONE=8; SUP=20; CLEAR=5.
7. Regions missed: range 3-14 (base 4); minimum 3 at T0=4.5 (w18:CC found), maximum 14 at KMIN=5 (10 at KMIN=4, 9 at RLOC=15).
8. False regions: range 9-24 (base 15); minimum 9 at E=(0.1,0.9), maximum 24 at RLOC=30 (20 at T0=4.5, 19 at SUP=10).
9. Women missed: range 0-3 (base 0). False women: range 1-7 (base 3).
10. Regions on priors: range 20-40 (base 34). No configuration finds a base-missed target other than w18:CC (T0=4.5); w03:MLO, w09:CC, w11:MLO are missed in all 34.
