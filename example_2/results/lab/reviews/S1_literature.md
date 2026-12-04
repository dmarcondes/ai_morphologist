# S1 — Literature notes: thermal/visible detectability of surface-laid mines from drones

Scope: a limited web search (~30 queries/fetches, 2026-11-28). I searched for the phenomenon only. I opened no dataset repositories, data pages, images or annotations.

Provenance tags (used everywhere below):
- **[OPENED]**: I read the full text or the relevant section myself. Local text copies are in /tmp.
- **[SNIPPET]**: the fact comes from a search-engine summary or snippet. I did not read the source itself.
- **[RECALL]**: from memory or general physics, with no source opened. Treat as unverified.
- **[COMPUTED]**: my own calculation.

Key sources:
- **S-Jan** [OPENED]: Janssen, de Jong, Winkel, van Putten (1996), "Detection of surface laid and buried mines with IR and CCD cameras, an evaluation based on measurements", SPIE 2765 (TNO-FEL). https://publications.tno.nl/publication/34620729/xwiHTt/janssen-1996-detection.pdf
- **S-Gal** [OPENED, text only]: Gallagher, Oughton, Kosecka (2025), "Multi-temporal Adaptive RGB and LWIR Fusion for YOLO-Based Landmine Detection from UAS", arXiv 2512.20487. https://arxiv.org/abs/2512.20487
  - This paper describes the Leavenworth, Kansas January/May campaign: 21 CEHC inert mines, surface-laid, 5–20(30) m, post-sunrise/noon/pre-sunset.
  - The companion dataset paper (AMLID, arXiv 2512.18738) was seen only as a snippet. Its data was not opened.
- **S-Mel** [OPENED]: Melton, Kelton et al. (2026), "UAV Thermal Imagery for Inert Ordnance Screening: Multi Campaign Dataset Development, Object Detection, and Practical Recommendations", arXiv 2609.01738. https://arxiv.org/abs/2609.01738
- **S-NPA** [OPENED]: Bajić, M. (2020), "Testing of RPAS with a thermal infrared camera to detect explosive devices at contaminated areas and validation of developed SOPs", Norwegian People's Aid report, Zagreb. https://www.npaid.org/files/Mine-action-and-disarmarment/Report-on-Testing-of-remotely-piloted-aircraft-systems-with-a-thermal-infrared-camera.pdf
- **S-Vue** [OPENED]: FLIR, "Vue Pro and Vue Pro R User Guide", doc 436-0013-10 Rev.110. https://groupgets-files.s3.amazonaws.com/flir/Vue_Pro_R/Vue-Pro-and-R-User-Manual.pdf
- **S-Tau** [OPENED]: FLIR Tau 2 datasheet (text layer). https://www.apliter.com/wp-content/uploads/2020/09/01-flir-tau-2-Datasheet.pdf
- **S-JMU** [OPENED]: JMU CISR, Munitions Reference Guide (mine dimension entries). https://www.jmu.edu/cisr/research/munitions-guide.shtml
- **S-RMA** [OPENED]: Yvinec, Milisavljevic, Beumier et al. (2017), "Remote Sensing for Non-Technical Survey", in *Mine Action: The Research Experience of the Royal Military Academy of Belgium*, IntechOpen, doi 10.5772/66691. https://www.intechopen.com/chapters/55000

---

## 1. Diurnal thermal contrast of surface-laid mines

**S-Jan [OPENED]**
- Setup: white sand, Dutch dunes at 52 N, August 1995, clear sky until 16:00, high humidity. DUDA scanner, 8–13.4 um, images every 30 min. Mines: metal AT (DM31, surrogates AT1–3 in aluminium), plastic AT (TMA-2/3/4/5, L128), AP mines, a "butterfly" mine, and false targets.
- All surface-laid mines, AP and AT, metal and plastic, were detectable over the full 24 h. They were lost only for "several minutes" at crossover. Buried mines were seen only around sunrise (08:00) and sunset (19:00).
- Apparent-temperature contrast:
  - Range −5 to +5 C. Metal mines (AT1–3) and a metal can show the largest swing.
  - Night (before 07:00, after 21:00): contrast positive for most mines, meaning mines warmer than sand in apparent temperature.
  - Main sign change: between 07:00 and 13:00, from positive to negative.
  - In general: maximum positive contrast at 00:00–03:00, maximum negative contrast around 14:00 (sand in full sun is hotter than the mine).
- Contact (thermocouple) contrast:
  - Small AP mines and solid-aluminium AT1 are negative almost all day.
  - Plastic-cased AT mines go positive between about 09:00 and 15:00, peak near noon, and swing by up to 12.5 C (L128, TMA-2, TMA-3).
  - The negative peak for all mines is about 16:00.
- Geometry effect: daytime contrast is "positive or negative depending on the side of the mine". The contrast between the top and the side of a surface mine is often as large as the contrast between the mine and the sand. This is the closest published statement to a sun-side hot rim and shadow-side cold rim. No explicit "crescent" wording.
- Metal vs plastic:
  - The top of a metal mine reads colder than its side all day. The paper attributes this to emissivity below 1 plus reflection of cold sky by the horizontal top.
  - Army-green painted metal mines: emissivity **≈0.9**.
  - Plastic mines between 09:00 and 16:00: top warmer than side, the opposite of metal. Attributed to higher emissivity of unpainted plastic than unpainted metal.
- Thermal properties quoted: k(Al) ≈ 237 W/m/K vs about 1 for sand. Heat capacity of plastic about 1.4–2.2 kJ/kg/K vs sand about 0.8. High-conductivity metal mines "adapt better to ambient".
- False-target contrast vs sand: glass, tile, rock, hole and can range from about 1 C to 7 C.

**Other diurnal sources [SNIPPET]**
- Miller (2002, TNO), bare-soil sand site:
  - Contrast +0.5 C at 21:43 rising to +1.6 C at 07:13, 0 at 09:13, negative by 16:28.
  - "Clear negative contrasts for some surface laid mines and for surface structure clutter."
- "Analysis of IR signatures of surface and buried antitank landmines", SPIE 4394:237 (2001); authors not checked. M19, M15 and VS-1.6 AT mines, MWIR and LWIR: contrast "substantial throughout the diurnal cycle except during thermal crossover periods after sunrise and sunset".
- RAND MR1608 appendix: thermal IR on surface mines works better at night than by day. Worst performance on non-uniform soil and on vegetation-covered soil.
- Controlled wind experiments (loam, FLIR SC3000): a surface AP simulant gave a strong negative signature, "mainly a result of its contrasting colour", i.e. solar absorptance.

**Inert-ordnance caveat (S-Mel [OPENED])**: inert items lack explosive fill. This changes their mass, density, heat capacity and internal heat transfer, so "the observed thermal behaviour cannot be assumed to completely represent live ordnance". This applies directly to the Kansas CEHC inert set. A hollow or plaster-filled inert mine has lower thermal inertia than a TNT-filled one: it warms and cools faster, more like a thin shell. [RECALL/physics for the last sentence.]

**Physics consistent with the above [RECALL]**
- An object lying on grass is poorly coupled to the ground through the air gap and canopy contact. It behaves like a thin shell: it heats strongly with sun on its top and cools radiatively to the sky at night.
- Small low-mass plastic AP mines track the air and canopy closely. Heavy AT mines lag.
- Bare or polished metal (ε about 0.05–0.3) reflects sky: very "cold" in LWIR under clear sky. Painted metal (ε about 0.9) reads close to true temperature.
- Low sun gives a lit side that is warmer and a shadowed side plus cast shadow on the grass that are cooler. The cool cast-shadow patch (a thermal shadow) can persist for minutes after the object moves, or after the sun moves.

**LWIR emissivities (8–14 um)**

| Surface | ε | Provenance |
|---|---|---|
| Army-green painted metal mine | ≈0.90 | S-Jan [OPENED] |
| Ordinary paints (FLIR table, LW) | 0.92–0.94 | [SNIPPET] |
| Aluminium paint | 0.27–0.67 | [SNIPPET] |
| Bare aluminium, untreated | 0.09 | [SNIPPET] |
| Bare aluminium, polished | 0.04–0.06 | [SNIPPET] |
| Bare aluminium, roughened | 0.18 | [SNIPPET] |
| Bare aluminium, weathered | about 0.9 | [SNIPPET] |
| Opaque plastics | 0.91–0.95 | [SNIPPET] |
| Green grass (ASTER-derived) | ≈0.98 | [SNIPPET] |
| Ice | 0.98 | [SNIPPET] |
| Snow | 0.8–0.9 | [SNIPPET] |
| Water | 0.93 | [SNIPPET] |
| Dry/senescent grass | about 0.94–0.97 | [RECALL] |
| Dry soil | about 0.92–0.95 | [RECALL] |
| Moist soil | about 0.95–0.98 | [RECALL] |
| Bakelite | about 0.93 | [RECALL] |
| Frost | about 0.97–0.99 | [RECALL] |
| Olive-drab / CARC-type paint | not found | — |

## 2. Frost, dew, green vegetation; best and worst month and time

**Published statements found**
- No published measurement of frost or dew effects on surface-mine LWIR contrast was found. The searches returned only buried-mine and moisture-migration papers [SNIPPET].
- S-Mel [OPENED], Tennessee, inert ordnance on short grass, tall grass, gravel and similar, in September, December, January and June:
  - Targets were most distinguishable directly after a change in solar exposure, up to about 30–60 min after sunrise, about 30–60 min after sunset, and right after cloud interrupts long direct sun.
  - "Tall vegetation appeared to change temperature more quickly than short grass or bare ground." Changes were faster in summer.
  - Near dusk, items hidden by vegetation in RGB still showed as "bright circular thermal anomalies".
  - Thermal shadows from vegetation disturbed when placing flags may have provided contextual cues.
- Nikulin, de Smet, Baur, Frazer, Abramowitz (2018), *Remote Sensing* 10(11):1672 [SNIPPET]:
  - Best time for raw thermal imaging of PFM-1: 12:00–14:00, peak sun.
  - Best time for the differential/time-lapse approach (DATI): 30–120 min after sunrise and after sunset.
  - Rocks increase false positives.
- de Smet & Nikulin (2018), "Catching 'butterflies' in the morning", *The Leading Edge* 37(5):367 [SNIPPET]: in the early morning, PFM-1 heated much faster than surrounding rocks.
- S-NPA [OPENED], Bosnia (Blagovac test site), surface UXO and mines, summer:
  - 2018 target-minus-ground contrast: median **0.35 C** at 09:00–09:17 vs **4.3 C** at 14:00–14:45. Mean 0.7 vs 4.1 C; range −1.4..4.3 vs 1..7.9 C.
  - July 2019: contrast positive on 2 of 3 days. On one day it was negative in the later hours and "not usable".
  - Iraq (arid): large positive daytime contrasts ("Mats' hand test": ordnance in the sun is much hotter than the soil).
- S-Gal [OPENED, Kansas campaign text]:
  - Conditions table, January / May:

    | | Post-sunrise | Noon | Pre-sunset |
    |---|---|---|---|
    | Ground temperature, January (C) | −10.9 | 8.5 | 2.8 |
    | Air temperature, January (C) | 9.9 | 20.7 | 18.9 |
    | Illuminance, January (lx) | 3,716 | 36,300 | 5,498 |
    | Ground temperature, May (C) | 21.4 | 33.5 | 34.4 |
    | Air temperature, May (C) | 22.6 | 27.4 | 24.7 |
    | Illuminance, May (lx) | 11,500 | 83,600 | 31,300 |

  - These January air temperatures are implausibly warm for Kansas. The ground temperature is about 20 C below the air temperature at post-sunrise. Treat the numbers as unreliable.
  - The text also says "plastic is a good thermal conductor". That is wrong: plastics have k ≈ 0.2–0.3 W/m/K.
  - Cross-condition test (models trained on all data), mAP@0.5 by condition:
    - January noon is best, 91.0% averaged over altitudes. May noon is worst, 73.3%; it collapses to 45.5% at 20 m.
    - At 5 m both January noon and May noon reach about 95%.
    - Authors' reading: winter mid-day gives "more stable thermal backgrounds from the dormant vegetation and frozen soil". May noon at altitude suffers "solar crossover … decrease in thermal contrast".
  - Per-condition breakdown (another analysis in the same paper):
    - Mean mAP ranges from 29.3% (May noon) to 50.8% (January afternoon). January generally beats May.
    - January order: afternoon 50.8 > morning 47.6 > noon 46.7.
    - May order: morning 36.1 > afternoon 35.4 > noon 29.3.
    - AP plastic: 8.1% (May afternoon) to 44.0% (January morning). AP metal: 7.5% (May noon) to 35.2% (January afternoon).
  - The paper is internally inconsistent. Elsewhere it says "all architectures struggled during January afternoon … thermal crossover and high cast shadows". It also says YOLOv11 peaked at January morning, 89.9%, with a 56% drop in January afternoon.
  - Pure LWIR: mean mAP 14.5% vs 51.1% for pure RGB. AP mines reach 1.2–2.0% at 100% LWIR.
  - **Implication: in this campaign the LWIR channel carried little stand-alone mine information, especially for AP mines.**

**Physics to expect in the Kansas frames [RECALL, not verified in literature]**
- Frost (January morning):
  - Frosted grass and soil are pinned near 0 C while the frost sublimates or melts. Latent heat of fusion is 334 kJ/kg; of sublimation, about 2.83 MJ/kg. This flattens the background.
  - Objects exposed to the sky (radiators with poor ground coupling) frost first and often most heavily. Their tops then also sit near 0 C, so contrast is low.
  - When the sun reaches them, frost on dark, low-mass tops clears first: the mine goes warm against a still-frosted background. A massive metal AT mine stays frosted or cold longest, giving a cold blob.
  - Frost is visible in RGB as white rime, which can mask colour and shape cues.
- Dew: the same pinning toward dew point, with evaporative cooling in the morning.
- Dormant dry grass (January):
  - Low thermal inertia. The straw top heats fast in sun and cools fast at night, so straw is strongly heterogeneous at noon.
  - Bare-soil patches and dense mats differ by several K.
  - Mines can be warmer or cooler than the straw depending on mass and colour.
- Green transpiring grass (May):
  - Latent cooling keeps the canopy within a few K of air temperature, so the background is spatially more uniform than dry straw.
  - Sunlit objects with low inertia get much hotter, so contrast is positive and large at mid-day. Bare soil is also hot and acts as a false alarm.
  - Larger canopy height and density occludes small AP mines in RGB and LWIR.
  - At high sun (69 deg in May) cast shadows are short, so shape cues from shadow are weak.

**Best and worst month/time, as published**: the only Kansas-like statement is S-Gal's (quoted above). Its two analyses conflict on January afternoon, but agree that January beats May and that May noon is worst at altitude. S-NPA (Bosnia, summer): afternoon far better than 09:00. Nikulin et al.: raw thermal best at 12–14 h; differential imaging best shortly after sunrise and sunset.

## 3. FLIR Vue Pro / Tau 2 display chain, optics, GSD

**S-Vue [OPENED]**
- Palettes in three groups:
  - "Linear": WhiteHot, BlackHot, GreenHot, Fusion, Ironbow.
  - "Contrast": Lava, Arctic.
  - "Alert": GreyRed, InstAlert.
- The palette maps the Scene-processed signal "to a range of 255 colors".
- Scene presets: Linear, **Default**, SeaOrSky, Outdoor, Indoor, Custom1, Custom2. "If unsure which setting to use, select Default."
- Manual controls:
  - ROI: the AGC statistics region; "Locked" freezes gain.
  - DDE: −20..100. Above 0 sharpens edges and raises fixed-pattern noise; below 0 smooths.
  - ACE: −8..8. Contrast weighting toward hot or cold content.
  - SSO, "percentage of colors that will be linearly mapped" (0–100%): "With SSO enabled, the difference in gray shades between two objects is more representative of the difference in temperature." So the non-SSO part is histogram-equalised, i.e. rank-like.
- JPEG output: the 8-bit image "has Scene and Palette processing applied". Radiometric (R) models also embed 14-bit raw data in the same JPEG. Video can be 8-bit MJPEG or H.264, or 14-bit TIFF.

**FLIR knowledge base, Tau 2 / Quark 2 [SNIPPET]**
- Linear, manual, auto-bright and once-bright AGC modes are "true linear transformations from 14-bit to 8-bit".
- HEQ, Information-Based (IB) and IB-HEQ modes are non-linear.
- DDE affects only the non-linear modes.

**Tau 2 product specification and LWIR application note [SNIPPET]**
- Plateau equalisation clips the histogram at the "plateau" value, limits slope ("max gain"), and sets mean brightness with the ITT midpoint.
- Default-looking settings appear in the FLIR application note figures: plateau 250, ITT 127, max gain 8. Not confirmed as factory defaults.

**[RECALL]** High plateau gives pure histogram equalisation. A low plateau and gain cap gives near-linear mapping.

**Conclusion**: with the "Default/Outdoor" Scene, the 8-bit value is a per-frame, plateau-equalised, partly rank-type mapping. It is not linear in radiance. The share that is linear depends on SSO (unknown). Absolute or inter-frame comparison of display values is invalid. Only within-frame ordering is roughly preserved.

**Palette guess**: the black → purple → red → orange/yellow → white order is FLIR **Ironbow**. Fusion is similar but runs more through blue/magenta. Lava and Rainbow-type palettes include greens and blues. [RECALL for colour sequences; names from S-Vue.]

**Optics** (Vue Pro 336: 336×256, 17 um VOx, 7.5–13.5 um)
- FOV with full-sensor digital output [SNIPPET of official datasheet]:

  | Lens | FOV |
  |---|---|
  | 6.8 mm | 45×35 deg |
  | 9 mm | 35×27 deg |
  | 13 mm | 25×19 deg |

- Analog video output is slightly narrower: 44×33, 34×26, 24×18 deg.
- NETD: <50 mK at f/1.0 (S-Tau [OPENED] for Tau 2).
- Vue Pro frame rate: 30 Hz, or 9 Hz for export versions.
- S-Gal [OPENED]: the Kansas campaign used a **Vue Pro R, 45 deg, 6.8 mm, 336×256**. The RGB camera was a RunCam 5 (Sony IMX377, 145 deg, 1920×1080) on a DJI Inspire 2.

**Blur [RECALL]**
- f/1.25-class lens and 17 um pitch: the diffraction spot at 10 um is about 2.44·λ·N ≈ 30 um, about 1.8 px.
- Total system blur (optics + detector + motion + JPEG) is typically about 1.5–2.5 px FWHM.
- S-NPA [OPENED] says measured spatial resolution is "always larger than theoretical" because of motion, vibration and thermal conditions. It used polished-aluminium (reads black) and black-painted (reads white) square markers of 5, 10 and 15 cm to calibrate.

**GSD at nadir [COMPUTED]** (GSD = H·pitch/f)

| Height | Vue 6.8 mm GSD | Footprint | Vue 9 mm | Vue 13 mm | RunCam 5 centre (fisheye, ≈1.15 mrad/px) |
|---|---|---|---|---|---|
| 5 m | 1.25 cm | 4.2×3.2 m | 0.94 cm | 0.65 cm | ≈0.6 cm |
| 10 m | 2.5 cm | 8.4×6.4 m | 1.9 cm | 1.3 cm | ≈1.15 cm |
| 15 m | 3.75 cm | 12.6×9.6 m | 2.8 cm | 2.0 cm | ≈1.7 cm |
| 20 m | 5.0 cm | 16.8×12.8 m | 3.8 cm | 2.6 cm | ≈2.3 cm |

- The RunCam 5 column assumes a 145 deg diagonal f-theta lens over the 1080p diagonal. It is approximate, and the GSD grows toward the image edges.
- Pixels on target with the 6.8 mm lens:
  - AP mines of 6–12 cm span 5–10 px at 5 m, but only 1.2–2.4 px at 20 m. That is below the Johnson detection threshold once blur is included.
  - AT mines of 27–33 cm span 22–26 px at 5 m and 5–7 px at 20 m.

## 4. Mine physical data

Dimensions: S-JMU [OPENED] unless marked. Shape, material and colour: [RECALL] unless marked. Heights for AT mines usually include the fuze.

| Mine | Class | Seen from above | Size (cm) | Height (cm) | Body | Usual colour |
|---|---|---|---|---|---|---|
| TM-62M | AT | disc + central fuze | Ø32 | 12.8 | steel | olive/grey-green |
| TM-62P(3) | AT | disc | Ø31–32 | 10 (P), 8.5 (P3) [JMU, labelled "Length"] | plastic | green/olive, brown |
| TM-46 | AT | disc | Ø30.5 | 10.8 | steel | olive |
| TM-57 | AT | disc | Ø31.6 | 10.2 | steel | olive |
| M15 | AT | disc | Ø33.3–33.7 | 15.0 (JMU); about 12.4–12.5 [RECALL] | steel | olive drab |
| M19 | AT | **square** | 33.2×33.2 | 9.4 | plastic | olive drab |
| M6 (A2) | AT | disc | Ø33.3 | 8.3 | steel | olive drab |
| VS-1.6 | AT | disc | Ø23.3 | 9.2 | plastic | sand/olive/brown |
| VS-2.2 | AT | disc | Ø23.0–24.2 | 11.5–11.8 | plastic | sand/olive |
| TC-6 (TC/6) | AT | disc | Ø27 | 18.5 | plastic, rubber-coated plate (JMU) | olive/sand |
| TMA-4 | AT | disc, 3 fuzes | Ø28.4 | 11.0 | plastic | olive |
| TMA-5(A) | AT | **rectangle** | 30–31.2 × 27.5 | 11.0–11.3 | plastic | olive |
| PT-Mi-Ba-III | AT | disc | Ø33 | 10.1 (11.0 on Wikipedia [SNIPPET]) | plastic | dark green/black |
| Type 72 AT | AT | disc | Ø27 | 10 | plastic | green |
| PMN | AP | disc | Ø11.2 | 5.6 | bakelite + rubber cover | brown/black, green |
| PMN-2 | AP | disc, cross-shaped plate | Ø12.0 | 5.3 | plastic + rubber | olive/khaki |
| PMA-1(A) | AP | **rectangular box** | 14 × about 7 | 3.0 | plastic | green/brown |
| PMA-2 | AP | small cylinder, star-shaped fuze head | Ø6.8 | 6.1 | plastic | olive/green |
| PMA-3 | AP | disc | Ø11.1 | 4.0 | plastic + rubber | black/olive |
| Type 72 AP | AP | disc | Ø7.8 | 3.8 | plastic | green |
| VS-50 | AP | disc | Ø9.0 | 4.5 | plastic | sand/olive |
| M14 | AP | disc | Ø5.6 | 4.0 | plastic | olive drab |
| PFM-1 | AP | **butterfly/wing** | 12 × 6.1 | 2.0 | LDPE plastic | green/sand/brown |
| POMZ-2 / 2M | AP | **cylinder on stake** | Ø6.0 | 13.0 / 10.7, plus stake | cast iron/steel | olive/rust |
| OZM-72 | AP | cylinder | Ø10.8 [RECALL] | 17.2 [RECALL] | steel | olive |
| PROM-1 | AP | cylinder (bottle) | Ø7.5 | 26.0 with fuze | steel | olive |
| M16(A1/A2) | AP | cylinder | Ø10.3 | 20.3 with fuze | steel | olive drab |
| Valmara 69 | AP | cylinder with prong fuze | Ø13.0 | 20.5 | plastic | olive/sand |
| PMD-6(M) | AP | **rectangle (box)** | 19 × 9 | 6.5 | wood | natural wood |
| MON-50 | AP (directional) | curved rectangle on legs | 22.6 × 5.6 | 15.6 | plastic | olive |
| M18A1 | AP (directional) | curved rectangle on scissor legs | 21.6 × 3.5 [RECALL] | 8.3 [RECALL] | plastic | olive drab |

Kansas set composition (S-Gal [OPENED]): 10 AT plastic, 2 AT metal, 3 AP metal, 6 AP plastic. The names are not in the text I read; they appear only in a figure.

## 5. Sun elevation at Leavenworth, KS (39.3 N, 94.9 W) [COMPUTED]

NOAA-type algorithm. Shadow length = height / tan(elevation).

**15 January (CST)**
- Sunrise about 07:45, sunset about 17:15.
- Solar noon **12:28 CST**, elevation **29.5 deg**.

| Local time | Elevation | Shadow per cm of height |
|---|---|---|
| 08:30 | 7.8 deg | 7.3 cm |
| 09:00 | 12.3 deg | 4.6 cm |
| 09:30 | 16.5 deg | 3.4 cm |
| 10:00 | 20.2 deg | 2.7 cm |
| 12:28 (noon) | 29.5 deg | 1.8 cm |
| 15:00 | 19.9 deg | 2.8 cm |
| 15:30 | 16.1 deg | 3.5 cm |
| 16:00 | 11.9 deg | 4.7 cm |
| 16:30 | 7.3 deg | 7.8 cm |

**15 May (CDT)**
- Sunrise about 06:10, sunset about 20:20.
- Solar noon **13:16 CDT**, elevation **69.4 deg**.

| Local time | Elevation | Shadow per cm of height |
|---|---|---|
| 07:00 | 8.8 deg | 6.5 cm |
| 09:00 | 31.7 deg | 1.6 cm |
| 09:30 | 37.5 deg | 1.3 cm |
| 10:00 | 43.2 deg | 1.06 cm |
| 13:16 (noon) | 69.4 deg | 0.38 cm |
| 15:00 | 59.5 deg | 0.59 cm |
| 15:30 | 54.5 deg | 0.71 cm |
| 16:00 | 49.1 deg | 0.87 cm |
| 18:00 | 26.2 deg | 2.0 cm |
| 19:00 | 14.7 deg | 3.8 cm |

Examples (shadow length, then in pixels at 5 m with GSD 1.25 cm):
- An AT mine 10 cm high casts about 18 cm of shadow at January noon (about 14 px). At May noon it casts about 4 cm (about 3 px).
- An AP mine 4 cm high casts about 7 cm at January noon and about 1.5 cm at May noon (about 1 px).
- S-Gal's "post-sunrise" and "pre-sunset" slots probably correspond to elevations below 15 deg, with long shadows. S-Gal itself describes pre-sunset as "high cast shadows" and noon as "minimal shadows".

## 6. How analysts and survey teams decide "mine"

**Published statements found**
- S-NPA [OPENED]:
  - NPA thermal survey is "subjective photointerpretation" by operators.
  - Uses Johnson criteria with critical dimension Lc = sqrt(Lx·Ly). N50, in resolution elements across Lc: **detection 1.5, classification 3, recognition 6, identification 12**. P = (N/N50)^E / (1 + (N/N50)^E), with E = 2.7 + 0.7·N/N50.
  - It recommends designing for **classification**, not detection, because detection-level resolution alone gives too many false alarms in clutter.
  - 2018: with a Zenmuse XT 640×512, 9 mm, 69 deg FOV, i.e. **GSD ≈3.2 cm at 15 m** [COMPUTED], targets with Lc ≈ 7–15 cm (PMR-2A, PMR-3, PROM-1, PMA-3, grenades) "were not visible" at 15 m or 30 m.
  - Systematic flights were then made at 2–10 m. Atmosphere is negligible below 10 m.
- S-Mel [OPENED]:
  - Recommendations: collect RGB and thermal together; include background-only imagery; balance coverage against pixels on target; keep qualified human review. The output is meant for prioritising technical survey or EOD, not for clearance.
  - The 15 m flights beat the 33 m flights, which had GSD about 2.6 cm (Boson+ 640).
- Baur, Steinberg, Nikulin, Chiu, de Smet (2020), "Applying Deep Learning to Automate UAV-Based Detection of Scatterable Landmines", *Remote Sensing* 12(5):859 [SNIPPET]: Faster R-CNN on RGB and multispectral imagery for PFM-1 and PMA-2.
- de Smet / Nikulin [SNIPPET]:
  - PFM-1 was identified by its shape plus its apparent thermal signature.
  - RGB at 10 m with a Phantom 4 Pro: 0.24 cm/px. Thermal at 10 m: 1.2 cm/px, with 77.9% average PFM-1 detection sensitivity.
  - Thermal hover at 2 m, 640 sensor: 0.26 cm/px.
- Vegetation-coverage study (*Remote Sensing* 16(12):2046, 2024) [SNIPPET]:
  - RGB at about 0.25 cm/px (about 10 m with a Phantom 4 Pro) chosen for small AP mines. 2 cm is taken as the smallest AP mine height, with most AP mines 2–8 cm high.
  - PFM-1 recall falls off sigmoidally with foliar cover; 0–20% cover has little effect.
- Generic Johnson [SNIPPET]: about 2 px across for detection, 8 for recognition, 13–14 for identification (50% probability, ΔT ≥ 2 C assumed). Drone thermal practice cited as 3×3 to 5×5 px minimum.
- S-RMA [OPENED]:
  - NTS remote sensing in Belgian Royal Military Academy projects works through **indirect indicators**, not individual mines. Indicators: trenches (long straight shadows), craters, abandoned agricultural land, forest edges, road crossings, river banks, poles, hilltops.
  - Minefields appear as homogeneous areas without human activity, with vegetation differing from the surroundings.
  - False alarms: tree and house shadows (mistaken for trenches), round tree crowns (mistaken for craters), pasture confused with bare soil.
- HALO / GICHD (JCWD 27.2, James, Riemersma, Pacheco; GICHD Angola report) [SNIPPET]:
  - HALO trialled TIR+RGB drones.
  - Overgrown trenches and bunkers are invisible to RGB/TIR. Lidar recovers them and is used to predict mine lines.
  - Old technical-survey lines were visible in imagery.

**Cues [mostly RECALL; partly supported above]**
- Regular geometric outline: circle, square or rectangle with sharp edges, size consistent with known types at the known GSD.
- Uniform, unnatural colour (olive/sand/black plastic), or specular highlights.
- Fuze or pressure-plate detail visible at fine GSD.
- Cast shadow consistent with sun azimuth and object height.
- Thermal blob of the same size and shape, with consistent sign across frames.
- **Repetition**: identical objects at regular spacing along lines.

**False-alarm sources reported**
- Rocks: S-Jan, Nikulin et al.
- Tiles, glass, holes, cans: S-Jan.
- Surface-structure clutter: Miller 2002.
- Disturbed vegetation and flags: S-Mel.
- Tree and house shadows, crowns: S-RMA.
- [RECALL] Animal burrows, dung, tufts and grass clumps, bare-soil patches (hot by day), puddles and wet patches (cold), litter.

**Miss causes reported**
- Vegetation occlusion and foliar cover (vegetation-coverage study; S-Mel; RAND).
- Small size and too few pixels at altitude (S-NPA; S-Gal; S-Mel).
- Thermal crossover (all diurnal sources).
- Colour matching the background: green or brown plastic on grass [RECALL; S-Gal attributes poor AP results to size and resolution].

## 7. Layouts in test fields and real minefields

**Real minefields**
- FM 20-32 (US) [SNIPPET]:
  - Row mining: AT rows at least 8 m apart. Spacing between mines or clusters 4–10 m, but constant within a row. At least 4 m between mines to prevent sympathetic detonation.
  - Standardised row minefield: 6 m between mines, 50 m between rows.
  - Standard-pattern minefield: clusters at 6 m centre to centre. Two rows 6 m apart form a strip; at least 3 strips.
- Soviet manual (1965, translated) [SNIPPET]: minelayer spacing 2 or 4 m. Rows 8–10 m minimum, 30–40 m maximum. Hand-laid fields: 4 m (5 paces) between mines.
- DTIC/ERIM study of Soviet fields (ADA092682) [SNIPPET]: 4.0–5.5 m between mines in a row, rows 25–50 m apart.
- CALL Newsletter 98-6 on Bosnia (FSU doctrine) [SNIPPET]: AT mines about 4 m apart in straight rows; rows staggered by 1 m and about 30 m apart (20–40 m); 3–4 AT rows at key sites.
- [RECALL] Soviet AP rows: mines 1 m or more apart, often in clusters near AT rows. Scatterable mines (PFM-1, VS-50, PTM) form random strips or ellipses rather than rows.

**Test fields**
- S-Jan [OPENED]: a single sandbox with mixed types side by side.
- S-NPA [OPENED]: 11 targets at known positions in a test site, plus calibration markers.
- S-Mel [OPENED]: items placed across varied surfaces; tall-grass items flagged.
- S-Gal [OPENED]: the text does not describe the Kansas layout (grid or spacing). The only figure caption I could read just lists the inventory.
- [RECALL] Test lanes (ITEP / CEN CWA 14747, US Army test lanes) put targets on a surveyed grid, typically 1 m or more apart in lanes, with known coordinates. Inert training sets are often laid out by type in rows for photography.
- Within a 4.2×3.2 m (5 m height) to 16.8×12.8 m (20 m height) frame:
  - A doctrinal real AT row at 4–6 m spacing would show at most 1–4 mines, in a line.
  - A test-field grid shows many objects at metre-scale regular spacing. Regularity is therefore a strong cue in test data but would not carry over to real minefields.

---

## Most decision-relevant facts

1. The Kansas campaign used a Vue Pro R 336, 6.8 mm, 45 deg lens (S-Gal). Thermal GSD is about 1.25 / 2.5 / 3.75 / 5.0 cm at 5 / 10 / 15 / 20 m. AP mines of 6–12 cm get only 1–2.5 px at 20 m and 5–10 px at 5 m, below Johnson classification needs (3 resolution elements) once 1.5–2.5 px blur is included.
2. NPA found surface mines and UXO with Lc of about 7–15 cm invisible in a 640-px, 69 deg thermal camera at 15 m (GSD about 3.2 cm), and recommends classification-level resolution because detection-level resolution gives too many false alarms.
3. In the Kansas paper, pure LWIR gave a mean mAP of 14.5% vs 51% for RGB, and 1–2% for AP mines. LWIR adds little on its own; 10–30% fusion was best.
4. The Vue Pro 8-bit output is a per-frame, plateau-equalised (partly rank-type) mapping. Only the SSO fraction is linear. Display values are not comparable across frames and not linear in radiance. The black-purple-red-yellow-white palette is Ironbow.
5. Surface-laid mines are detectable in LWIR almost all day, except near crossovers after sunrise and before or after sunset. On sand the contrast is about ±5 C: positive at night, sign flip during the morning, most negative about 14:00 (S-Jan). In Bosnia, summer contrast was median 0.35 C at 09:00 vs 4.3 C at 14:00 (S-NPA).
6. Painted metal mines (ε ≈ 0.9) read colder on top than on their sides (sky reflection), while plastic tops read warmer than their sides by day. The contrast between the top and the side of one mine is about as large as the contrast between the mine and the ground. Expect half-moon or rim patterns, not uniform blobs.
7. The Kansas paper reports January better than May overall and May noon the worst, collapsing at 20 m. Its two analyses contradict each other on January afternoon, and its temperature table looks unreliable.
8. Inert mines differ thermally from live ones (S-Mel). Lower-mass, unfilled bodies follow air and sun faster, so published live-mine crossover times do not transfer directly.
9. Sun elevation in January is only 12–20 deg at 09–10 h and 15–16 h, and 29.5 deg at noon, giving shadows 1.8–4.7× object height. In May it is 32–43 deg at 09–10 h and 69 deg at noon (shadow 0.38× height). Shadows are a strong RGB cue in January and in morning or evening frames, and almost absent at May noon for AP mines (about 1 px at 5 m).
10. Frost or dew pins the background near 0 C (or near dew point) and may coat object tops. Expect very low thermal contrast at January post-sunrise until sun-lit, low-mass objects clear first. Massive metal stays cold longest. This is physics from memory; no surface-mine measurement was found.
11. Documented false alarms: rocks, tiles, glass, holes and cans (1–7 C contrast on sand), surface-structure clutter, shadows, disturbed vegetation. Documented misses: foliar cover (sigmoid; little effect below about 20% cover), small size, and crossover.
12. Real AT minefields: mines 4–6 m apart in straight rows, rows 20–50 m apart (Soviet, Bosnia, FM 20-32). At most a few mines in a line fit in one 4–17 m frame. Dense regular grids are a test-field feature and would not carry over to real minefields.
