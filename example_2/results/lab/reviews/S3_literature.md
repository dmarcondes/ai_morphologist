# S3 — Literature notes: low sun, mine geometry, interpreter cues, May mornings, display chain, JPEG

Scope: about 30 searches and fetches, 2026-11-29. I searched for the phenomenon only. I opened no dataset page, repository, image archive or annotation file. Text copies of the sources I opened are in /tmp/S3/lit/*.txt, and the computation scripts are /tmp/S3/lit/sun.py and irr.py. This file adds only to S1_literature.md and S2_literature_may.md. I do not repeat what they established: Janssen 1996, the NPA report, Melton 2026, Gallagher 2025, the Boson AGC application note, the Vue Pro manual, GSD tables, the S1 mine-dimension table, the dew and canopy numbers, and the occlusion model.

Tags:
- **[OPENED]**: I read the source text.
- **[SNIPPET]**: search-result summary only.
- **[RECALL]**: my background knowledge; no source opened.
- **[COMPUTED]**: my own arithmetic, shown.

New sources opened:

| Tag | Reference | Copy |
|---|---|---|
| **Hong02** | Hong, Miller, Borchers, Hendrickx (New Mexico Tech) and Lensen, Schwering, van den Broek (TNO-FEL), "Land mine detection in bare soils using thermal infrared sensors", Proc. SPIE 4742 (2002). This is the "Miller 2002" of S1, which S1 had only as a snippet. https://publications.tno.nl/publication/34607629/OzMRPZ/miller-2002-effect.pdf | miller.txt |
| **Cre03** | Cremer, de Jong, Schutte, Liao, Baertlein, "Detectability of surface-laid landmines with a polarimetric IR sensor", Proc. SPIE 5089 (2003). https://publications.tno.nl/publication/34618713/NrzQLp/pub52367.pdf | pol.txt |
| **Mes02** | Messelink, Schutte, Vossepoel, Cremer, Schavemaker, den Breejen, "Feature-based detection of landmines in infrared images", Proc. SPIE 4742 (2002) preprint. https://publications.tno.nl/publication/34618806/5DiBOh/pub55069.pdf | feat.txt |
| **Nik18** | Nikulin, de Smet, Baur, Frazer, Abramowitz, "Detection and identification of remnant PFM-1 'butterfly mines' with a UAV-based thermal-imaging protocol", *Remote Sens.* 10(11):1672 (2018). Full text read via the Semantic Scholar PDF; S1/S2 had only snippets. | nik2.txt |
| **Qiu23** | Qiu, Guo, Hu, Jiang, Luo, "Joint fusion and detection via deep learning in UAV-borne multispectral sensing of scatterable landmine", *Sensors* 23(12):5693 (2023), PMC10303520 (Europe PMC full text) | s23.txt |
| **SUL26** | Lekhak, Pulakurthi, Joshi, Bhatta, Ientilucci, "SULAND v2 …", arXiv 2607.28996 (2026). I read the paper text only, not its data. | suland.txt |
| **HS26** | "Benchmarking deep learning and statistical target detection methods for PFM-1 landmine detection in UAV hyperspectral imagery", arXiv 2602.10434 (2026) | hs.txt |
| **TauPS** | FLIR, "Tau 2 Product Specification", 102-PS242-40 Rev 131 (2013). http://prodfc989.pic34.websiteonline.cn/upload/FLIR_Tau2_Product_Spec.pdf | spec.txt |
| **TauIDD** | FLIR, "Tau 2 / Quark Software IDD", 102-PS242-43 Rev 120 (2013), Table 3-6 "Factory Default". http://prodfc989.pic34.websiteonline.cn/upload/FLIR_Tau2_Quark_Software_IDD.pdf | idd.txt |
| **XT2** | DJI, "Zenmuse XT 2 User Manual" v1.0 (2018.04). https://groupgets-files.s3.amazonaws.com/flir/XT-2/Zenmuse-XT2-User-Manual.pdf | xt2.txt |
| **FLIR-KB** | FLIR OEM knowledge base, "What is the occasional clicking sound made by the Tau2 camera? What is FFC?" (web page) | — |
| **MN19** | Obermoller, Norton, Michel, Haroldson, "Assessing UAVs equipped with thermal infrared to locate and capture white-tailed deer fawns", Minnesota DNR research summary (2019) | mn.txt |

---

## Q1. Low sun: the directional thermal signature of a raised body

**(a) Warm sun-facing flank, cool top or shaded side**

- **Cre03 [OPENED]** (TNO sand lane, surrogate PMN, DM31 and TM-62 on bare sand, 16 July 2002, evening; camera looking west, 70 deg off nadir):
  - When the sun is in the specular direction (elevation 20 deg, azimuth 267–270 deg), the LWIR intensity of the mines rises by about 2 W m⁻² sr⁻¹ above the emission-only model. The rise is largest on metal DM31s, and the polarisation sign flips.
  - So at low sun, reflected sunlight, not just emission, contributes to the LWIR signature of glossy tops viewed near the specular geometry. Away from that geometry the specular model works.
- **Cremer, de Jong, Schutte, Johnson, Baertlein (2002), "Surface mine signature modeling for passive polarimetric IR", SPIE 4742 [SNIPPET, via ResearchGate summary]**:
  - "the tops of the landmines are much cooler than the sides that have been warmed up by the sun".
  - A "shade" region was still seen while a cloud blocked the sun, because that surface "has not been heated by the sun".
  - This is the closest published statement to a sunward-warm-flank / cool-top dipole for a surface mine. It is in oblique view, not nadir.
- **Thermal anisotropy outside the mine literature [SNIPPET]**:
  - Over land scenes, sunlit-side minus shaded-side view differences exceed 8 K (Minnis et al. 2004, JGR, doi 10.1029/2003JD004471).
  - In urban scenes, nadir and oblique views differ by up to 10 C depending on sun–sensor geometry (Toulouse, RSE 2011).
  - Lava-flow and planetary work attributes emission excess and deficit to viewing the hot sunlit and cold shadowed sides of rocks.
  - So the phenomenon is generic. No nadir UAV study of a mine-sized crescent or dipole was found.
- **What a nadir camera sees [COMPUTED + RECALL]**:
  - A nadir camera sees vertical sides only off-axis. Their projected width is h·tanθ, where θ is the view angle; at the Vue 45 deg frame edge (θ = 22.5 deg) that is 0.41·h. A 10 cm AT side is then about 4 cm, or 3 px at 5 m.
  - Chamfers, domes and rounded rims are visible at nadir everywhere in the frame. These are what should carry a sun-side crescent.
  - On the anti-sun half of a dome, the surface faces away from the beam and gets only diffuse sky light.

**(b) Thermal shadow**

- **Hong02 [OPENED]**: in the TNO test-lane MWIR mosaics, sunny dry day, 6 Aug 1998, 10:37–13:06 CEST, 1.4 mm GSD: "Dark lines around the surface-laid mines are due to thermal shadows". Under wet conditions, "Small shadow changes in the figure are due to differences in measurements times". This is the only published mine-specific statement of a cold shadow fringe I found. Bare soil, not grass.
- **US DoD dictionary, "thermal shadow" [SNIPPET]**: "The tone contrast difference of infrared linescan imagery which is caused by a thermal gradient which persists as a result of a shadow of an object which has been moved." So persistence is the defining property, and it depends on the thermal inertia of the shadowed surface.
- **Fixed versus moving shadows [SNIPPET]**:
  - US patent 10202135: parked-vehicle shadows cool pavement, and infrared shadows are often smaller than, or absent compared with, visible shadows.
  - Wind-turbine study, *Sensors* 2009, PMC3260618: fast-moving blade shadows "completely disappear" in thermal images. A shadow must stay in place long enough to cool the surface.
- **Grass responds in seconds [SNIPPET]**: "Leaf cooling curves: measuring leaf temperature in sunlight", *Funct. Plant Biol.* (CSIRO, fp05300). After sudden shading, the leaf cooling time constant averaged **about 17 s**, and leaves are a single-time-constant system. Schymanski et al. (PLoS ONE 2013) also give leaf thermal time constants of tens of seconds.
- **Implication [RECALL + above]**:
  - On a green canopy, the cold thermal shadow tracks the visible shadow within about a minute. It does not lag or persist, except on bare soil or thatch (higher inertia), where it lags minutes.
  - The sun's azimuth moves about 9–13 deg/h in the Kansas morning [COMPUTED from the Q1d table]. Over a 10–20 min flight a 60 cm shadow sweeps only about 10–25 cm, so its thermal and visible images coincide.

**(c) Direct-beam irradiance on a horizontal top, a vertical sun-facing side and a 45 deg chamfer [COMPUTED]**

Formulas (sun elevation e):
- Horizontal top: cos(incidence) = sin e.
- Vertical face toward the sun: cos e.
- 45 deg chamfer facing the sun: cos(e − 45°).
- 45 deg chamfer facing away: max(0, sin(e − 45°)).
- DNI = 1361·0.7^(AM^0.678), with Kasten–Young air mass (Meinel clear-sky; ±15%).

| e | AM | DNI W/m² | top | vertical side | 45° chamfer, sunward | 45° chamfer, away | side/top |
|---|---|---|---|---|---|---|---|
| 10° | 5.6 | 433 | 75 | 427 | 355 | 0 | 5.7 |
| 20° | 2.9 | 653 | 223 | 613 | 592 | 0 | 2.7 |
| 30° | 2.0 | 770 | 385 | 667 | 744 | 0 | 1.7 |
| 45° | 1.4 | 867 | 613 | 613 | 867 | 0 | 1.0 |
| 60° | 1.15 | 919 | 796 | 459 | 887 | 238 | 0.58 |
| 70° | 1.06 | 938 | 882 | 321 | 850 | 397 | 0.36 |

- Below about 45 deg elevation, the sunward flank or chamfer gets more beam than the top: 2.7–5.7× at 10–20 deg. The anti-sun half of a dome gets no beam at all.
- So in January all day, and in May up to about 3 h after sunrise or from 3 h before sunset, a domed or chamfered body should show a warm crescent on its sun side and a cool anti-sun half. This holds for low-inertia shells (inert replicas).
- Near May noon (e ≈ 70 deg) the top dominates and the pattern becomes a uniform warm disc.
- Diffuse sky light (about 50–120 W/m² clear sky [RECALL]) adds to all faces and softens the contrast.

**(d) Sun position and shadow length, lat 39.0 N [COMPUTED]**

Method:
- Declination δ from the Spencer series: −21.3 deg on 15 Jan, +18.7 deg on 15 May.
- sin e = sinφ sinδ + cosφ cosδ cosH, where H is the hour angle (15 deg/h from solar noon).
- Azimuth (from N, clockwise) = atan2(−sinH cosδ, cosφ sinδ − sinφ cosδ cosH).
- Sunrise/sunset: cos H0 = (sin(−0.833°) − sinφ sinδ)/(cosφ cosδ). Half-day lengths: 4.86 h (Jan) and 7.14 h (May).
- Shadow length per unit height = 1/tan e (flat ground).
- Times are solar time. Clock time for Leavenworth (94.9 W): solar noon is about 12:28 CST in January and about 13:16 CDT in May (S1).

| Slot | 15 Jan: e / az / shadow·h⁻¹ | 15 May: e / az / shadow·h⁻¹ |
|---|---|---|
| sunrise + 1 h | 9.0° / 127° / 6.3 | 10.1° / 74° / 5.6 |
| sunrise + 2 h | 17.6° / 138° / 3.2 | 21.5° / 83° / 2.5 |
| sunrise + 3 h | 24.3° / 151° / 2.2 | 33.1° / 92° / 1.5 |
| solar noon | 29.7° / 180° / 1.75 | 69.7° / 180° / 0.37 |
| sunset − 3 h | 24.3° / 209° / 2.2 | 33.1° / 268° / 1.5 |
| sunset − 2 h | 17.6° / 222° / 3.2 | 21.5° / 277° / 2.5 |
| sunset − 1 h | 9.0° / 233° / 6.3 | 10.1° / 286° / 5.6 |

- In May the morning sun is almost due **east** (74–92 deg) and the evening sun almost due **west**. Shadows therefore point roughly W and E, not N as in January (SE/SW sun).
- Cast-shadow lengths in RunCam-centre pixels (≈0.6/1.15/2.3 cm px⁻¹ at 5/10/20 m, from S1):

  | Slot | AP mine, h = 4 cm | AT mine, h = 11 cm |
  |---|---|---|
  | May SR+1 | 22 cm (38/20/10 px) | 62 cm (103/54/27 px) |
  | May SR+3 | 6 cm (10/5/3 px) | 17 cm (28/15/7 px) |
  | May noon | 1.5 cm (2.5/1.3/0.6 px) | 4 cm (7/3.5/1.8 px) |
  | Jan noon | 7 cm (12/6/3 px) | 19 cm (32/17/8 px) |

- In grass the shadow lands on blade tops and is broken up. The visible part is shorter by roughly canopy height × cot e [RECALL geometry].

## Q2. Shape and height of common inert-replica types

Dimensions are from S1 (JMU [OPENED]) unless marked. Top form, fuze and colour are [RECALL] unless marked. H/D is [COMPUTED].

| Type | Footprint (mm) | H (mm) | H/D | Body / colour | Top form |
|---|---|---|---|---|---|
| PMN | Ø110 (pressure plate Ø100) [SNIPPET Wikipedia] | 53–56 | 0.50 | bakelite, brown/black; black rubber cover [SNIPPET] | flat rubber-covered top spanning nearly the whole disc; side fuze/striker boss and safety pin on the flank |
| PMN-2 | Ø120–122 | 53–54 | 0.44 | plastic, olive/khaki | black rubber **X/cross**-shaped raised plate on top [SNIPPET]; side arming knob |
| PMA-1(A) | ≈140×70 | 30 | 0.21 (vs width 0.43) | plastic, green/brown | rectangular box with hinged lid; fuze at one end |
| PMA-2 | Ø68 | 61 | 0.90 | dark-green plastic [OPENED Wikipedia] | small cylinder; **six-petal star plunger** on top, usually the only part showing when buried [OPENED Wikipedia] |
| PMA-3 | Ø111 | 40 | 0.36 | plastic + black rubber | flat rubber-sleeved disc, no central well |
| PFM-1 | 120×61 | 20 | 0.16 (vs length) | LDPE, green/sand/brown | butterfly wing with a raised fuze tube along one edge |
| VS-50 | Ø90 [OPENED Wikipedia] | 45 [OPENED] | 0.50 | plastic, olive/sand | **central neoprene pressure pad** [OPENED] on a stepped top; ribbed sides |
| TS-50 | Ø90 | 45 [SNIPPET] | 0.50 | plastic, "ribbed" case, olive/brown/sand [SNIPPET] | central pressure pad; large plastic arming cap |
| Type 72 AP | Ø78 | 38 | 0.49 | green plastic | flat top with slightly raised pressure plate |
| M14 | Ø56 | 40 [SNIPPET] | 0.71 | olive-drab plastic | flat pressure plate with indented **yellow arrow** and A/S marks [SNIPPET] |
| POMZ-2(M) | Ø60 | 107–130 + stake | ≈2 | cast iron, segmented, olive/rust | upright cylinder with fuze on top, on a wooden stake |
| OZM-72 | Ø108 | 172 | 1.6 | steel, olive | cylinder; fuze well top centre |
| MON-50 | 226×66 | 155 | — | plastic, olive | curved rectangular box on folding legs; convex face |
| TM-62M | Ø320 | 128 with fuze [OPENED Wikipedia] | 0.40 | steel, olive/grey-green | flat top, **central fuze** protruding [OPENED: "central fuze"]; P/P2 are plastic with ribbed sides, P3 smooth [OPENED] |
| TM-57 | Ø316 | 102 | 0.32 | steel, olive | central fuze well with raised boss; secondary well on the side |
| TM-46 | Ø305 | 108 | 0.35 | steel, olive | slightly convex top with central fuze well; side well |
| M15 | Ø337 | 125 (150 per JMU) | 0.37–0.45 | steel, olive drab | central fuze with pressure ring; carry handle |
| M19 | 332×332 square | 94 | 0.28 | plastic, olive drab | square; central pressure-plate fuze; carry handle |
| VS-1.6 | Ø222–233 | 92 | 0.40 | plastic, sand/olive/brown | large central pressure plate; ribbed sides |
| VS-2.2 | Ø230–242 | 115–118 | 0.49 | plastic, sand/olive | as VS-1.6 |
| TMA-4 | Ø284 | 110 | 0.39 | plastic, olive | flat top with **three fuze wells** in a triangle |
| PT-Mi-Ba-III | Ø330 | 101–110 | 0.32 | bakelite, dark green/black | **domed** top (the whole dome is the pressure plate); central fuze underneath |
| TC-6 | Ø270 | 185 | 0.69 | plastic, rubber-coated top | domed, rubber-coated pressure plate |

Notes:
- AP blast mines cluster at H/D ≈ 0.4–0.7. AT blast mines cluster at H/D ≈ 0.3–0.5. Fragmentation stakes and bounding mines are taller than they are wide.
- Inert training replicas are often painted or cast copies and may lack rubber covers, or carry "INERT" markings or other colours [RECALL].

## Q3. Photo-interpreter cues and confusers

- **The classical elements [SNIPPET]** (textbook lists: IGNOU units; Wikipedia, "Aerial photographic and satellite image interpretation"):
  - The elements are tone/colour, size, shape, texture, pattern, shadow, site, association and height. They are often ranked as first order (tone), second order (texture, shape, size, pattern) and third order (location, association, shadow, height).
  - Shadow "may provide an idea of the profile and relative height of a target".
- **Nik18 [OPENED]** (Vue Pro R 640, 13 mm, 10 m AGL, GSD 1.2 cm; RGB orthomosaic 0.24 cm px⁻¹; low grass and rubble):
  - Identification rested on **shape** plus thermal tone: "due to the characteristic 'butterfly' shape …". The aluminium KSF-1 casing elements "will always appear cooler than their surrounding environment and have a distinctive shape, making them easy to detect".
  - Sensitivity was 65.4–84.6% over four flights, with 9 false positives.
  - "rocks increased the likelihood of false positives in thermal infrared detection".
  - Mines under soil or vegetation had thermal differences "insignificant". The method "may have limited potential … in areas of dense vegetation cover".
  - No mention of shadow as a cue.
- **Qiu23 [OPENED]** (UAV multispectral camera, scatterable mines, about 60% of mines partly obscured by vegetation): "there were many leaves, stones, and plant rhizomes that were similar in color and shape to the mines, which may have caused false alarms." Strip-shaped mines were mislocalised when weeds covered the main body.
- **SUL26 [OPENED]** (RGB, PFM-1 and PMA-2, grass and gravel; text only):
  - Surface targets are "easily confused with natural clutter such as shadows, stones, soil texture, vegetation, and background objects".
  - Out-of-distribution misses came from "background clutter, vegetation, shadows, reduced contrast, viewpoint variation, or partial occlusion". False positives were "background regions containing target-like shapes or textures".
- **HS26 [OPENED]** (hyperspectral, PFM-1): the largest false alarms were "non-target objects and aeropoints (ground control points)". Survey markers recur as top confusers (cf. S2 §7).
- **Mes02 [OPENED]** (classical IR, TNO/Delft): uses a gradient-direction Hough transform for discs and a disk white/black top-hat after Gaussian blur. Both are fused by Mahalanobis or Fisher classifiers. It targets "disk-shaped landmines", with polarity-specific top-hats for positive and negative contrast. This is the closest published classical pipeline to a "shape + tone" detector.
- **Optical deep-learning paper [SNIPPET]** ("Deep learning-based real-time detection of surface landmines using optical imaging", ResearchGate 378221461): false positives included "shadows". I found **no paper that uses the cast shadow as a positive mine cue** in UAV imagery. Shadows appear only as confusers.
- **Grass-meadow analogue (fawn search) [SNIPPET]**:
  - c-drone.fr guide: after sunrise, false positives multiply: "molehills, stones". Operators confirm hits in RGB, to tell a fawn from "a leveret, a cat or a molehill".
  - MN19 [OPENED] reports "groundcover quickly illuminated with the TIR camera and caused many false positives".
  - These are the only explicit molehill statements found. Cow pats and flowers were not found in any mine paper.
- **Which cues work at which pixel size [RECALL, consistent with the S1 Johnson numbers and the S2 AIU pixel thresholds]**:

  | Pixels across the object | Usable cues |
  |---|---|
  | about 1–3 | tone only (thermal sign, colour contrast); everything else is unreliable |
  | about 5–10 | size and round/square shape |
  | above about 15–20 | texture, fuze or plate detail, rim |

  - Shadow is usable whenever its length exceeds about 2 px. By the Q1(d) table that holds at May SR+1..+3 and at January noon at 5–10 m, but not at May noon above about 5 m for AP mines.
  - Pattern (regular spacing) and association (flags, disturbed grass, S2) work at any GSD in test fields.

## Q4. Late-spring green grass: early morning and late afternoon

- **Nik18 [OPENED]** (NY, low grass and rubble, summer):
  - Sunrise 06:45 at 15 C, warming to 21.1 C by 10:00.
  - "The PFM-1 landmines begin the day cooler than their host environment, rapidly rise in temperature after direct heating from the sun relative to background, and subsequently equilibrate with their environment by midday."
  - Small plastic mines "do not retain temperature as well as their environmental host".
  - Best time for differential (time-lapse) imaging: 30–120 min after sunrise and sunset.
  - This is the only measured sign sequence for a low-mass plastic surface mine near grass: **negative at sunrise, crossover and then positive within roughly the first hour of direct sun.**
- **MN19 [OPENED] / 2023 summary [SNIPPET]** (Minnesota, May–June meadows, Zenmuse XT, 45–60 m):
  - "the sun quickly heated vegetation reducing the temperature differential".
  - The 2023 summary says detection was adequate just after sunrise, "deteriorated" as the sun rose, and "about 3 hours after sunrise it was no longer possible".
  - The study recommends night or cloudy flights.
  - This is grass-canopy evidence that sunlit meadow heterogeneity (sunlit tops, litter, molehills) builds up within 1–3 h of sunrise in late spring.
- **Hong02 [OPENED]**: rain or wet surfaces gave an "enormous damping effect" on target and clutter contrast; the display gain had to be raised sixfold. Some surface mines then showed "clear negative contrasts", i.e. a crossover. This complements the S2 dew notes: a wet morning both flattens contrast and can flip the sign.
- **Leaf LWIR transmittance [SNIPPET]**:
  - Gerber et al. (2011), RSE, PROSPECT-VISIR, measured to 14 µm: thermal-IR leaf transmittance "is generally supposed to be negligible" for fresh leaves. Dry leaf samples are the exception and were "not negligible", up to about 0.35 somewhere in the IR; band not confirmed.
  - Richardson et al. (2021), *New Phytol.*: 8–14 µm reflectance is 4–8% in mature leaves, so ε ≈ 0.92–0.96 with τ taken as 0.
  - **Conclusion: one fresh green blade is effectively opaque at 8–14 µm.** A covered body is hidden from LWIR exactly as from RGB; it shows only through gaps or by heating the blades in contact with it. Dry thatch may pass a little.
- **Morning crossover timing on green grass [COMPUTED, first-order]**:
  - At May SR+1 (e = 10 deg) the beam on a horizontal top is about 75 W/m², vs about 430 W/m² on a sun-facing flank (Q1c).
  - A dry, insulated, low-mass top with α = 0.9 and h = 10 W m⁻²K⁻¹ then gains αS/h ≈ +7 K on the top and up to about +35 K on the sunward flank. Minus sky-radiation loss (about −4 to −8 K), a dry top crosses above air within roughly the first hour after sunrise. A dewed top is held near wet-bulb until dry (S2: 10–40 min of direct sun).
  - The green canopy itself stays near air or dew point.
  - **Predicted morning crossover of a plastic replica top against grass: about 0.5–1.5 h after sunrise. The sunward flank crosses earlier than the top**, consistent with Nik18 and with Melton's 30–60 min window (S1).
  - Filled steel AT mines lag later (S2 τ table).
- **Late afternoon [RECALL + COMPUTED]**:
  - At SS−1 the top gets about 75 W/m², while sky loss stays at about 60–100 W/m². Low-mass tops fall to air or below before the canopy does.
  - Expect the evening crossover of low-mass plastic about 1–2 h before sunset. The **west-facing flank stays warm longest** (Q1c).
  - Massive bodies stay warm after sunset (S2).
  - No published mine-on-green-grass time series by hour was found (as in S2).

## Q5. Display chain of drone thermal cameras (additions to S1/S2)

- **AGC families, TauPS §3.3.2.6 [OPENED]**:
  - Modes: plateau equalisation (parameters plateau value, max gain, ITT midpoint, ROI, IIR filter), linear histogram, manual, auto-bright and once-bright. FLIR "generally … recommends the plateau equalization algorithm".
  - The linear-histogram slope is m = 255/(14bit₉₅% − 14bit₅%). The 5–95% midpoint maps to the ITT midpoint, and output is clipped to 0..255. This mode is itself a 5% tail rejection on each side.
  - The IIR AGC filter is n′ = n·α/256 + n′₋₁·(256−α)/256. A low α means the AGC reacts slowly when a hot object enters the field, which carries AGC memory across consecutive frames.
- **Factory defaults, TauIDD Table 3-6 [OPENED]**:

  | Parameter | Factory default |
  |---|---|
  | AGC algorithm | Plateau Equalization |
  | Plateau level | **150** |
  | Max gain | **12** |
  | AGC midpoint | 127 |
  | AGC filter | 64 |
  | AGC ROI | full frame (−50%..+50%) |
  | Video palette | 0, white hot |
  | DDE | automatic, spatial threshold/index **25** |
  | FFC interval | **3600 frames** (high gain), 1350 frames (low gain) |
  | FFC temperature delta | listed as "0x000A (1.1C)" |
  | FFC warning | 60 frames |
  | Isotherm thresholds | 90/92/95% |

  - TauPS says a DDE index of 17 means no enhancement; above 17 sharpens. So the factory DDE (25) sharpens, which supports the S2 expectation of ringing around small blobs.
  - The S1 "plateau 250, max gain 8" values were figure examples, not defaults. A user's GUI readout of 150 / 8 / 127 (EEVblog [SNIPPET]) is close to these defaults.
  - Vue Pro "Scene" presets may override these values; their parameter values are not published (not found).
- **Palette applied after 8-bit AGC [OPENED]**:
  - TauPS §3.3.2.7: palettes are "look-up tables or LUTs" applied to the 8-bit output, with up to 15 palettes.
  - XT2: "The temperature range of the image is mapped to 256 colors and displayed in the 8-bit JPEG".
  - Therefore inverting the palette (nearest-colour lookup into the 256-entry LUT) recovers the 8-bit AGC value, up to JPEG/chroma error (Q6).
  - [RECALL] Ironbow's dark and white ends have small colour steps per index, so inversion is least precise exactly at the hot and cold extremes, where small targets saturate.
- **ROI and ACE/SSO in DJI XT/XT2 [OPENED XT2]**:
  - ROI options are "Full", "Sky excluded (33%)" and "Sky excluded (50%)".
  - Scene presets are Linear, Default, Sea/Sky, Outdoor, Indoor, Manual and Custom. ACE > 0 gives "more contrast to hotter scene content". SSO "defines the percentage of the histogram" allotted linearly.
  - Gain modes are High, Low and Auto (default). NEdT is <50 mK at f/1.0.
  - The H20T manual [SNIPPET] adds DDE, contrast and brightness, and auto/manual FFC.
  - The "information-based" equalisation (IB-HEQ) is listed for the Tau family (S1 snippet; Tau SWIR manual [SNIPPET] says max gain "effects automatic and information based" modes). Its algorithm is not published in anything I opened.
- **FFC events [OPENED TauPS, FLIR-KB]**:
  - "Output data is frozen throughout the FFC event (nominally 0.4 sec)"; the KB says about 0.5 s. The image "just prior to the shutter moving is frozen and displayed until the FFC process finishes".
  - Automatic FFC is triggered by elapsed time or camera-temperature change. The camera needs a "long" FFC when the core crosses about 0, 40 or 65 C.
  - At the default 3600 frames, the interval is **2 min at 30 Hz**, or 6.7 min if counted at 9 Hz [COMPUTED; whether the count runs at the 30 Hz internal rate is not stated].
  - **Signature in a sequence [RECALL]**: about 12–15 duplicate frames at 30 Hz, then a step change in the fixed-pattern/offset (slow vignetting or "dome" drift relaxes). Through per-frame AGC this shows as a global brightness or contrast shift.
  - Su et al. (*Remote Sens.*, Semantic Scholar PDF [SNIPPET]): NUC pauses delay the thermal frame relative to the RGB trigger during flight. This is a time-registration error, which they corrected with yaw and Δt.
- **NEDT and blur**:
  - <50 mK at f/1.0 for Tau 2 and XT2 [OPENED].
  - Diffraction plus a 100%-fill detector at Nyquist, λ = 10 µm [COMPUTED]:

    | Pitch | f-number | Optics MTF | Combined MTF | Airy diameter |
    |---|---|---|---|---|
    | 17 µm | f/1.25 | 0.54 | **0.35** | 30.5 µm = 1.8 px |
    | 17 µm | f/1.4 | 0.49 | 0.31 | 2.0 px |
    | 12 µm | f/1.0 | 0.49 | 0.31 | 2.0 px |
    | 12 µm | f/1.25 | 0.37 | 0.23 | 2.5 px |

    - Formulas: optics MTF = (2/π)[acos x − x√(1−x²)], x = ν/(1/λN); detector MTF = sinc(½) = 0.64.
    - So a 12 µm Boson behind a fast lens is diffraction-limited at about 2–2.5 px. The Vue Pro lens f-number (about 1.25–1.4) is [RECALL].
  - **Bolometer time constant [SNIPPET]**: Boson "nominally 8 msec" (datasheet); Tau 2/Quark 2 about 12 ms, with about 10 ms measured on a Tau 640 (FLIR support note). The blur has an exponential tail (first-order system).
  - **Motion smear [COMPUTED]**: smear = v·τ, with the tail to about 3τ. At 3 / 5 m/s and τ = 12 ms that is 3.6 / 6 cm (tail 11 / 18 cm), i.e. **about 3–5 px at 5 m (GSD 1.25 cm) and about 1 px at 20 m**, along track.
- **RGB–thermal parallax [COMPUTED + SNIPPET]**:
  - For a nadir view of flat ground with parallel optical axes, the inter-lens baseline B maps to a constant ground offset equal to B. In pixels that is B/GSD.
  - B = 3 / 5 / 8 cm gives 2.4 / 4.0 / 6.4 thermal px at 5 m, and 0.6 / 1.0 / 1.6 px at 20 m (6.8 mm, 17 µm).
  - Height relief adds only B·Δz/H. A 30 cm relief with B = 5 cm adds 0.75–3 mm: negligible.
  - Boresight error dominates. Each 0.5 deg of misalignment adds H·tan 0.5° = 4.4 cm at 5 m and 17.5 cm at 20 m.
  - Timing offset adds v·Δt: 3 m/s × 33 ms = 10 cm. Speth et al. (2022, *J. Field Robot.*, 5.4 cm baseline [SNIPPET]) dropped frames during fast turns because of exactly this.
  - Published baselines: Speth's rig 5.4 cm [SNIPPET]. Duo Pro R and XT2/H20T baselines were not found; the Duo R body is 41×59 mm [SNIPPET], so a few cm.
  - The Kansas rig used separate cameras (Vue Pro R plus RunCam 5 on an Inspire 2, S1). Its baseline and synchronisation are unknown. Expect a frame-specific registration error of several cm to dm, dominated by boresight and timing, not by parallax.

## Q6. JPEG / H.264 in drone imagery (short)

- 4:2:0 subsampling stores one chroma sample per 2×2 luma block. Colour detail softens at saturated edges, while brightness stays sharp. PSNR on luma can rate a chroma-damaged image as near-perfect [SNIPPET, forasoft/inverity explainers].
- **Consequences [RECALL + COMPUTED]**:
  - **Block sizes**: in JPEG 4:2:0 the MCU is 16×16 luma pixels and each chroma 8×8 DCT block covers 16×16 luma pixels. H.264 macroblocks are 16×16 luma with 8×8 chroma.
  - **Small objects lose colour**: a 2–6 px object is covered by only 1–3 chroma samples per axis. Its chroma is averaged with the surround. A 2×2 px object aligned to the grid keeps its mean chroma, but a misaligned one keeps only about 25–50% of its chroma contrast. Coarse chroma quantisation (JPEG chroma tables are about 2× coarser than luma at the same quality factor) removes most of the remaining high-frequency chroma.
  - **Frame statistics**: per-frame chroma variance is much smaller than luma variance. Chroma noise appears as 16 px blotches.
  - **Thermal palettes**: Ironbow/Fusion pixels lose palette fidelity at hot or cold specks (e.g. a 2 px white core inside purple becomes a pinkish blend). Palette inversion should use a luma-weighted nearest-colour match, or the Y channel alone where the palette's luma is monotonic [RECALL].
- **Typical quality factors [RECALL]**: DJI and FLIR stills are Q about 90–95 (4:2:0, sometimes 4:2:2 on newer DJI). Action-camera H.264 at 1080p runs about 20–60 Mb/s, 8-bit 4:2:0. Neither was verified for the RunCam 5 or the Vue Pro.

---

## What is new relative to the S1/S2 literature files

1. **Published sun-side signature**: Cremer et al. 2002 ([SNIPPET]) state that surface-mine tops are "much cooler than the sides that have been warmed up by the sun". Cre03 ([OPENED]) shows the low-sun specular solar term adds about 2 W m⁻² sr⁻¹ to LWIR intensity, strongest on metal.
2. **Thermal-shadow fringes are published**: "Dark lines around the surface-laid mines are due to thermal shadows" (Hong02, [OPENED]; this is S1's "Miller 2002"). On grass, leaf τ ≈ 17 s, so a thermal shadow on green canopy coincides with the visible shadow and does not persist.
3. **Irradiance geometry [COMPUTED]**: below 45 deg elevation, sunward flanks and chamfers get 1.7–5.7× the beam on the top, and anti-sun faces get none. This predicts a warm sunward crescent in January all day and at May SR+1..+3 and SS−3..−1, and a uniform disc at May noon.
4. **May sun azimuth [COMPUTED]**: 74–92 deg in the morning and 268–286 deg in the evening, vs 127–151 / 209–233 deg in January. Shadows and crescents in May point E–W, not N–S. May SR+1 shadow is 5.6× height (an AT mine casts about 60 cm, about 100 RGB px at 5 m).
5. **Mine table**: H/D ratios (AP about 0.4–0.7, AT about 0.3–0.5) and top forms (rubber covers, cross plate, star plunger, three fuze wells, domed PT-Mi-Ba-III and TC-6), partly verified.
6. **Measured morning sequence for a low-mass plastic mine**: cooler than background at sunrise, rapid heating with direct sun, equal by midday (Nik18, [OPENED]). Predicted crossover against grass is about 0.5–1.5 h after sunrise, flank before top [COMPUTED].
7. **Grass-meadow analogue (fawn surveys)**: sunlit meadow clutter (molehills, stones, sunlit groundcover) destroys small-target thermal contrast within about 3 h after sunrise in May–June (MN19 [OPENED]; [SNIPPET] for the 3 h figure).
8. **Fresh leaves are opaque at 8–14 µm** (τ negligible; ε ≈ 0.92–0.98) [SNIPPET Gerber 2011, Richardson 2021]. Covered bodies are invisible in LWIR as in RGB.
9. **Documented confusers**: leaves, stones and plant rhizomes (Qiu23 [OPENED]); shadows, stones, soil texture, target-like textures (SUL26 [OPENED]); aeropoints/GCPs (HS26 [OPENED]); rocks (Nik18 [OPENED]). No paper uses the cast shadow as a positive cue.
10. **Tau 2 factory AGC defaults** [OPENED IDD]: plateau equalisation, plateau 150, max gain 12, midpoint 127, AGC IIR filter 64, full-frame ROI, DDE auto index 25 (sharpening; 17 = neutral). The S1 "250/8" values were figure examples.
11. **Palette is a 256-entry LUT on the 8-bit AGC output** (TauPS, XT2 [OPENED]). Inverting the palette recovers the AGC value up to JPEG error. The linear-histogram mode is a 5–95% stretch.
12. **FFC**: output frozen about 0.4–0.5 s, default every 3600 frames or on 1.1 C core change [OPENED]. This gives duplicate frames plus an offset step, and an RGB–thermal timing offset (Su et al. [SNIPPET]).
13. **Blur budget [COMPUTED + SNIPPET]**: diffraction plus detector MTF at Nyquist ≈ 0.35 (17 µm, f/1.25). Bolometer τ ≈ 8–12 ms gives 3–5 px along-track smear at 5 m and 3–5 m/s.
14. **RGB–thermal registration [COMPUTED]**: a parallel-axis baseline gives a constant B offset (1–6 px). Boresight (4–18 cm per 0.5 deg) and capture-time offsets (about 10 cm) dominate. Height relief is negligible.
15. **4:2:0 chroma**: objects of 2–6 px keep only a fraction of their colour contrast, and chroma statistics are block-smoothed at 16 px [RECALL/COMPUTED].

## Searched for and NOT found

- A nadir UAV (or any) image study naming a "crescent", "half-moon" or "dipole" thermal signature of a mine, UXO or stone at low sun.
- Measured thermal-shadow cooling (K) or persistence on grass or soil beside a surface mine.
- Any surface-mine paper using the cast shadow as a positive detection cue, or reporting shadow-length/height reasoning.
- False alarms from flowers, cow pats, bare-soil patches or litter in mine-detection papers. Molehills appear only in the fawn-search literature.
- A measured hour-by-hour LWIR contrast of plastic or metal surface mines on green, transpiring grass in late spring, morning or afternoon.
- Vue Pro Scene-preset parameter values (plateau, gain, SSO, ACE per preset), the IB-HEQ algorithm description, and the Vue Pro lens f-number from a FLIR source.
- Published lens-to-lens baselines for the Duo Pro R, XT2 or H20T, and any statement on the Kansas rig's camera synchronisation.
- Quality factor and chroma format of RunCam 5 video and Vue Pro JPEG.
- The rubber/neoprene status and colours of the specific inert (CEHC) replicas.
