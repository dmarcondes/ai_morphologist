# Literature review: the physics of surface-laid landmines in drone RGB + LWIR imagery

Scope: this review covers the phenomenon, not detection methods. No dataset, annotation or sample-image files were opened. Only the text of papers, datasheets and articles was read.

Tags: **[S]** means the statement comes from the cited source. **[I]** means it is our own inference or a calculation and has not been verified by a source. Where a value comes from general knowledge (standard ordnance references), it is tagged **[S-ref]** and should be checked against ORDATA or Jane's before it carries weight.

---

## 0. The source that most likely describes our data

**Gallagher & Oughton (2025), "AMLID: An Adaptive Multispectral Landmine Identification Dataset for Drone-Based Detection", arXiv:2512.18738** (https://arxiv.org/abs/2512.18738), and its companion **Gallagher, Oughton & Košecká (2025), "Multi-temporal Adaptive RGB and LWIR Fusion for YOLO-Based Landmine Detection from UAS", arXiv:2512.20487** (https://arxiv.org/abs/2512.20487). We read only the text. We did not open the Zenodo record. These papers match our description exactly: 21 mine types, Kansas, January and May, post-sunrise/noon/pre-sunset, and 5/10/15/20 m. Key facts:

- **Site.** A controlled site in Leavenworth, Kansas, with "relatively homogeneous soil properties". All mines are surface laid **[S]**.
- **Mines.** 21 inert simulants from the U.S. Army Counter Explosive Hazards Center (CEHC). They are "verified to match the external dimensions, material composition, and surface characteristics" of live mines **[S]**.
  - Plastic AT (10): TM-62, TM-46, TMP-3, TC/2.4, VS-HCT2, SB-81, M19, TC-3.6, TC-6, CV-PT-MI-BA.
  - Metal AT (2): TM-57, MON-100.
  - Plastic AP (6): POMZ-2M, VS-MK2, VS-50, PP MI-NA 1, PMN, APERS No.4.
  - Metal AP (3): OZM-72, OZM-3, Type-69 **[S]**.
- **Cameras.** The thermal camera is a **FLIR Vue Pro R, 336 × 256, 6.8 mm lens, 45° FOV, 7.5–13.5 µm**. The RGB camera is a **RunCam 5 (Sony IMX377), 1920 × 1080, 145° FOV**. Both sit in a 3D-printed side-by-side mount on a DJI Inspire 2 **[S]**.
- **Processing.** Frames come from video every 120 frames (2 s). The two streams were fused post-flight by "feature alignment" and alpha-blending the LWIR layer over an unmodified RGB base at α = 0, 0.1, …, 1.0 (11 levels). Images are JPEG. Registration was checked visually on "mine boundaries, ground markers" **[S]**. So **ground markers are present in the scene** **[S]**.
- **Environment (Table 1, period averages)** **[S]**:

| | Jan post-sunrise | Jan noon | Jan pre-sunset | May post-sunrise | May noon | May pre-sunset |
|---|---|---|---|---|---|---|
| Ground T (IR thermometer), °C | −10.9 | 8.5 | 2.8 | 21.4 | 33.5 | 34.4 |
| Air T (1.5 m, shade), °C | 9.9 | 20.7 | 18.9 | 22.6 | 27.4 | 24.7 |
| Illuminance, lx | 3,716 | 36,300 | 5,498 | 11,500 | 83,600 | 31,300 |

  [I] These numbers are odd. A January air temperature of 20.7 °C is very warm for Leavenworth. In January the ground was colder than the air at every time of day (by up to 21 K at dawn, which suggests frost and strong radiative cooling). In May the ground was 6–10 K warmer than the air at noon and in the evening. Use them as relative indicators only.
- **Reported observations** (detector-performance proxies, not physics measurements) **[S]**:
  - Pure LWIR is far weaker than RGB, and it gets worse with altitude: mAP 81.6% at 5 m and 32.4% at 20 m, against 95.0% and 87.6% for pure RGB.
  - AP mines are much harder to detect than AT mines.
  - **May noon was the worst condition, collapsing at higher altitude.** The authors attribute this to "thermal crossover effects".
  - **January noon** gave "more favourable thermal contrast … more stable thermal backgrounds from the dormant vegetation and frozen soil".
  - **January afternoon** was hurt by "thermal crossover and high-cast shadows".
  - Pre-sunset had "high cast shadows". Noon had "minimal shadows".
  - In LWIR, mines appear "as bright spots against cooler soil".
  - Plastic AT mines were detected better than metal AT mines.

## 1. Thermal signatures of surface-laid mines

**Mechanism.**
- A surface mine is a finite slab with different thermal inertia (P = √(kρc)), absorptivity and emissivity from the ground. It is also decoupled from the soil's heat reservoir by its body and the air gaps inside **[S: Janssen 1996; Martinetti 2025]**.
- Contrast is driven by **direct solar loading** more than by the air–ground temperature difference. Martinetti et al. (2025, "Humanitarian demining: comparing diurnal landmine thermal detection simulations with real field tests", U. Twente, https://www.utwente.nl/en/et/dpm/chair/ms/HE/Research/Projects/Demining/materiale/martinetti-et-al-2025-landmine-detection-revision-rel4.pdf) found that "direct sun radiation was the primary mechanism … and not the ambient temperature differential". They also found that surface vegetation "severely limits" detection **[S]**.

**Diurnal cycle and crossovers.**
- **Janssen et al. (1996, "Detection of surface laid and buried mines with IR and CCD cameras", SPIE 2765, TNO, https://publications.tno.nl/publication/34620729/xwiHTt/janssen-1996-detection.pdf)** used an 8–13.4 µm scanner over a sandbox with metal and plastic AP and AT mines (TMA-2/3/4/5, LI-28, DM-31 and others) in August **[S]**:
  - All surface mines were detectable over the whole 24 h except for "several minutes" at crossover.
  - Contrast was **positive at night** (maximum 00:00–03:00) and **decreased 07:00–13:00 through zero to negative**, with **maximum negative contrast around 14:00**.
  - The magnitude grew again 14:00–18:00 and was stable at "several °C" overnight.
  - Average apparent contrast ranged over **−5 to +5 °C**. Metal mines and cans showed the largest swing (−5 → +5 °C). Solid plastic showed the smallest.
  - **The contrast between the top and the side of a mine is of the same order as the mine–background contrast.** Between 09:00 and 16:00, plastic and metal mines behaved oppositely in this top/side pattern.
  - Note the sign convention: on sand in summer, mines were *cooler* than sand in the early afternoon.
- **Nikulin et al. (2018, "Detection and identification of remnant PFM-1 'Butterfly Mines' with a UAV-based thermal-imaging protocol", Remote Sens. 10:1672, https://doi.org/10.3390/rs10111672)** flew a FLIR Vue Pro R 640, 13 mm, at 10 m over a de-vegetated rubble lot with low grass in September, New York **[S]**:
  - PFM-1s "begin the day **several degrees cooler** than their environmental background in the early morning hours shortly after sunrise". They then "rapidly rise in temperature after direct heating" and "equilibrate with their environment **by midday**".
  - Air temperature was 15 °C at sunrise (06:45) and 21.1 °C at 10:00. The best flights were 06:30–07:15.
- **Miller (TNO, 2002)**, on bare soil (buried mines): contrast peaked at about 1.6 °C near 07:13 and fell to 0 by 09:13. "Two hours later the mine cannot be detected" **[S, via search excerpt; https://publications.tno.nl/publication/34607629/OzMRPZ/miller-2002-effect.pdf]**.
- The RIT scene-generation review says crossovers occur "in general … just after sunrise and just after sunset, but are heavily" dependent on thermal mass. It also reports a **contrast inversion of the same mine on rocky soil versus compost**: the background sets the sign **[S, via search excerpt; https://repository.rit.edu/cgi/viewcontent.cgi?article=1852&context=article]**.

**Wind and weather.**
- Wind reduces the size of the signature without shifting its phase (modelling). Van Dam et al. (2004, SPIE 5415, "Controlled field experiments of wind effects on thermal signatures of buried and surface-laid land mines") found a possible negative correlation between wind speed and surface-mine signature, though the result was "non-conclusive" **[S]**.
- [I] Overcast skies remove solar forcing and raise the sky radiance. Expect much smaller contrasts (well under 1 K) and no clear crossover structure.
- [I] Moist soil raises soil thermal inertia and adds evaporative cooling. This tends to make sunlit mines warmer than the background by day.

**Metal versus plastic.**
- **Bare or shiny aluminium** has ε ≈ 0.04–0.3 in 8–14 µm, so it reflects the cold sky and reads "radiometrically inaccurately too cold". Nikulin et al. (2018) found that aluminium KSF-1 casing parts "will always appear cooler than their surrounding environment" **[S]**.
- A clear zenith sky reads about −20 to −40 °C in 8–14 µm, at least 20 K below air temperature. Overcast cloud base reads close to air temperature **[S: DTIC AD0619456, "Effective clear sky temperatures in the 8–14 micron band", https://apps.dtic.mil/sti/tr/pdf/AD0619456.pdf; Mallama, NASA ILRS sky camera paper; EPJ Web Conf 89:03005 (2015)]**.
- **Painted steel** (olive drab military mines) has ε ≈ 0.85–0.95, so in emission it behaves like plastic. Its high conductivity makes the body nearly isothermal and lets it equilibrate faster **[S: emissivity tables, Engineering Toolbox / Fluke; AMLID companion paper discussion]**.
- **Plastic** has low conductivity, so its top surface heats quickly under sun and stays thermally decoupled from the body. Janssen found that solid plastic gave the smallest diurnal swing **[S]**.
- [I] Inert simulants may be solid plastic or resin-filled rather than TNT-filled. Their thermal mass may then differ from real mines, but they will still lag the low-inertia grass canopy.

**Typical magnitudes.** On bare ground, surface mines show apparent contrasts of **1–5 K**, and occasionally up to 10 K in strong sun on sand. Contrast is near 0 at crossovers, which last minutes to about an hour **[S: Janssen 1996; Miller 2002; Martinetti 2025]**.

## 2. Background physics: grass and soil

**Emissivities (8–14 µm).**
- Green grass: 0.98, or 0.983 from the ASTER library.
- Soil: 0.955 band-averaged (0.90–0.95 in generic tables), with a lower value of about 0.91 in the 8–9.2 µm quartz restrahlen band.
- Painted surfaces: about 0.9–0.96.
- Black or thick plastics: about 0.92–0.97.
- Oxidised aluminium: 0.2–0.4. Polished aluminium: below 0.1.
- Rusted metal: about 0.8.
- **[S: arXiv:2001.09191 "Estimation of building rooftop temperature from high spatial resolution aerial thermal images"; Engineering Toolbox emissivity table; Fluke "Emissivity – Metals"]**.
- Konza Prairie (Kansas) grasses: emissivity "close to unity", nearly constant with wavelength, emission angle, land practice and **season** **[S: Palluconi, Kahle, Hoover & Conel 1990, "The spectral emissivity of prairie and pasture grasses at Konza Prairie, Kansas", NTRS 19920030693]**. So differences between dormant and green grass are **real temperature differences, not emissivity differences**.

**Green (transpiring) grass.**
- Well-watered turf keeps its canopy **within about 1 °F (0.5 K) of air temperature** at midday in summer.
- Turf under drought stress or wilting runs about **14 °F (≈8 K) hotter**, reaching about 45 °C from 1–4 pm.
- Bare soil and synthetic surfaces run roughly 10–40 K hotter than natural grass in summer.
- **[S: Sportsfield Management Online, "How hot is the turf canopy during the day?" (2017), https://sportsfieldmanagementonline.com/2017/08/15/how-hot-is-the-turf-canopy-during-the-day/8919/; SFMA "Natural Grass Athletic Fields"]**.
- [I] Implication for May noon: a green lawn at about air temperature (≈27 °C) forms a **uniform, cool, low-texture** background. **Bare-soil patches are much hotter** (the measured "ground" temperature was 33.5 °C, likely biased by bare patches). Sunlit mine tops should be **warmer than green grass** by roughly 5–20 K. Shaded sides and mine edges sit near air temperature. The scene histogram becomes **bimodal (grass versus soil)**. Under per-frame AGC, the mines then compete with hot soil patches for the top grey levels.

**Dormant (dry) grass.**
- Dead thatch has very low thermal inertia and no transpiration. In sun its tips heat strongly within minutes. At night it cools radiatively to well below air temperature, with frost on clear nights. The January post-sunrise "ground" reading was −10.9 °C against 9.9 °C air **[S: AMLID Table 1]**.
- Burned and unburned (litter-covered) Kansas prairie have "distinctly different diurnal surface radiative temperatures" **[S: Asrar et al. 1988, "Radiative surface temperatures of the burned and unburned areas in a tallgrass prairie", NTRS 19880050191; no numbers in abstract]**.
- [I] In January the low sun (about 30° elevation at noon at 39° N) and cold, possibly frozen soil keep the mean ground below air temperature. Thatch texture is **high-frequency and blotchy** (sunlit tufts against shaded gaps), with spatial spreads of several K.

**Shadows.**
- [I] When a shadow moves, the shadowed area cools with the time constant of the surface: minutes for thin grass leaves and thatch, tens of minutes for bare soil and the mine body. So an LWIR "thermal shadow" trails the visible shadow on soil, but on grass it is short.
- [I] A mine's own shadow in the morning and late afternoon produces a cool crescent on the side away from the sun. This is consistent with Janssen's observation that top/side contrast is as large as mine/background contrast. The AMLID authors report high cast shadows pre-sunset and minimal shadows at noon **[S]**.

**Scene spread.** [I] Within a 5–20 m scene, expect a total range of about 5–15 K at noon in May (green grass at air temperature, soil +10 K, mines and markers hotter still) and about 5–10 K in January.

## 3. Mines: sizes, materials, shapes

Values are the main body dimensions: diameter × height (D × H) or length × width × height (L × W × H), in mm. **[S-ref]** marks values from standard references (Wikipedia, citing Jane's Mines and Mine Clearance and ORDATA), recalled or checked through web search. Verify before relying on them.

| Mine | Class | Body | Shape | Size (mm) |
|---|---|---|---|---|
| PMN | AP blast | Bakelite, black rubber top | round | 112 × 56 |
| PMN-2 | AP blast | olive plastic, rubber cross | round | ~121 × 53 |
| PMA-1 | AP | plastic, hinged | rectangular | ~140 × 70 × 30 |
| PMA-2 | AP | plastic | round (star fuze) | 68 × 61 |
| PMA-3 | AP | plastic/rubber | round | 111 × 40 |
| PFM-1 | AP scatterable | LDPE, green/sand/brown | winged "butterfly" | 120 × 61 × 20 |
| VS-50 / TS-50 | AP blast | plastic, sand/olive | round | 90 × 45 |
| VS-MK2 | AP blast | plastic | round | 90 × 32 |
| M14 | AP blast | plastic | round | 56 × 40 |
| Type 72 | AP blast | green plastic | round | 78 × 38 |
| PP-Mi-Na 1 | AP blast | green plastic | square-ish | 91.5 × 71.5 × 47 [S: lexpev.nl] |
| APERS No.4 (Israel) | AP blast | plastic | round | ~70 × 50 (uncertain) |
| POMZ-2/-2M | AP stake frag. | cast iron (simulant: plastic per AMLID) | cylinder on stake | 60 × 107–130 |
| OZM-72 | AP bounding | steel | cylinder | 108 × 172 |
| OZM-3 | AP bounding | cast iron | cylinder | 75 × 120 |
| Type 69 (China) | AP bounding | cast iron | cylinder | ~61 × 114–168 |
| PROM-1 | AP bounding | steel | cylinder | 75 × ~260 with fuze |
| M16 | AP bounding | steel | cylinder | 103 × 199 |
| Valmara 69 | AP bounding | plastic | cylinder | 130 × 205 |
| MON-50 | AP directional | plastic | curved rectangle | 226 × 66 × 155 |
| MON-100 | directional (AMLID: "AT metal") | steel | dish | 236 × 83 |
| TM-46 | AT | steel (AMLID: plastic simulant) | round | 305 × 108 |
| TM-57 | AT | steel | round | 316 × 102 |
| TM-62M / TM-62P | AT | steel / plastic | round | 320 × 128–135 |
| TMA-4 | AT | plastic | round | 284 × 110 |
| TMA-5 | AT | plastic | rectangular | 313 × 275 × 113 |
| VS-1.6 / VS-2.2 | AT | plastic | round | 222 × 92 / 230 × 115 |
| VS-HCT2 | AT | plastic | square body, round centre | 260 × 128 [S: Wikipedia "VS-HCT mine"] |
| SB-81 | AT | plastic | round | 230 × 90 [S: Wikipedia "SB-81 mine"] |
| TC/2.4 | AT | plastic | round | 204 × 118 |
| TC/3.6, TC/6 | AT | plastic | round | 270 × 145, 270 × 185 [S: Wikipedia "TC/3.6 and TC/6 mines"] |
| M15 | AT | steel | round | 337 × 125 |
| M19 | AT | plastic | **square** | 332 × 332 × 94 |
| PT-Mi-Ba-III | AT | bakelite | round | 330 × 108 |
| TMRP-6 | AT | plastic + steel EFP plate | round | ~290 × 130 |

- [I] In AMLID, **AT mines span 20–34 cm** in their largest dimension. **AP mines span 6–12 cm**, except MON-100 at 24 cm. Almost all are **round**. M19 is square. VS-HCT2 and PP-Mi-Na 1 are squarish.
- [I] Bounding and stake mines (OZM, Type 69, POMZ) are tall cylinders, so in nadir view they show a small disc. Off-nadir they show a side face and a shadow. Laid on their side, they look elongated.
- **Source of simulants.** U.S. training simulants come from the Army CEHC (Fort Leonard Wood) **[S: AMLID]**. Commercial replicas, such as those from Inert Products LLC, are another source. Some simulants differ in material from the originals; AMLID lists TM-46 and POMZ-2M as plastic **[S/I]**.

## 4. Imaging geometry

Ground sample distance at nadir: GSD = h · p / f (pixel pitch p, focal length f). The figures below are [I] calculations from datasheet values.

| Camera (LWIR) | p (µm) | f (mm) | IFOV (mrad) | GSD at 5 / 10 / 15 / 20 m (cm) |
|---|---|---|---|---|
| **Vue Pro R 336, 6.8 mm (AMLID)** | 17 | 6.8 | 2.50 (45°/336 = 2.34) | **1.2 / 2.4 / 3.6 / 4.8** |
| Vue Pro R / Duo Pro R 640, 9 mm | 17 | 9 | 1.89 | 0.94 / 1.9 / 2.8 / 3.8 |
| Vue Pro R / Duo Pro R 640, 13 mm | 17 | 13 | 1.31 | 0.65 / 1.3 / 2.0 / 2.6 |
| Vue Pro R / Duo Pro R 640, 19 mm | 17 | 19 | 0.89 | 0.45 / 0.9 / 1.3 / 1.8 |
| Zenmuse XT2 640, 9/13/19/25 mm | 12 | 9–25 | 1.33–0.48 | 0.67–0.24 / 1.3–0.48 / 2.0–0.72 / 2.7–0.96 |
| Zenmuse H20T (640, 13.5 mm) | 12 | 13.5 | 0.89 | 0.44 / 0.89 / 1.3 / 1.8 |
| Mavic 2 Ent. Advanced (640, ~9 mm) | 12 | ~9 | ~1.33 | 0.67 / 1.3 / 2.0 / 2.7 |
| Mavic 2 Ent. Dual (Lepton 160×120, 57°) | 12 | ~1.9 | ~6.2 | 3.1 / 6.2 / 9.3 / 12.4 |
| Autel EVO II Dual 640T (13 mm) | 12 | 13 | 0.92 | 0.46 / 0.92 / 1.4 / 1.8 |

- The Vue Pro R datasheet gives these FOVs: 336 with 6.8 mm, 45° × 35°; 640 with 9/13/19 mm, 69°/45°/32°. Analog output is 640 × 480, so the 336 is **upsampled** on analog output **[S: FLIR Vue Pro R datasheet 16-0510, https://www.unmannedsystemstechnology.com/wp-content/uploads/2018/02/FLIR-VUE-Pro-R-Datasheet.pdf]**.
- Nikulin et al. report 1.2 cm/px at 10 m with the 640/13 mm configuration **[S]**.

**AMLID-type camera (native 336 px across 45°).** Native thermal pixels spanned by each target [I]:

| h (m) | 30 cm AT | 12 cm AP | 6 cm AP |
|---|---|---|---|
| 5 | 24 | 9.6 | 4.8 |
| 10 | 12 | 4.8 | 2.4 |
| 15 | 8 | 3.2 | 1.6 |
| 20 | 6 | 2.4 | 1.2 |

- If the 640 × 512 frame covers the thermal FOV, the thermal image is **upsampled about 1.9×**. In frame pixels, a 30 cm AT mine is then about 46/23/15/11 px and a 6 cm AP mine about 9/4.6/3/2.3 px at 5/10/15/20 m. The information content is still that of the native grid.
- **RGB inside the thermal FOV.** The RunCam 5 spreads about 1920 px over a horizontal FOV of roughly 120–130°: a 145° wide-angle or fisheye lens, with strong barrel distortion. The central 45° therefore holds about 650–700 RGB pixels, so the **RGB effective resolution in a 640-wide thermal-FOV frame is about native (≈1 px per frame pixel)**: about 0.65/1.3/1.95/2.6 cm/px at 5/10/15/20 m. Fisheye compression away from the centre lowers it further [I].
- If instead the frame shows the full RGB FOV, the thermal footprint covers only about the central third of the width [I]. Check this against the frames.
- [I] Calibrate the GSD empirically. AT mines of about 30–33 cm (TM-62 at 32 cm; M19 a 33.2 cm square) make excellent scale bars. A 2% altitude error, or the Inspire 2 barometric altitude error of ±0.5 m, causes a 10% size error at 5 m.

## 5. Uncooled microbolometer image formation

- **Sensitivity and accuracy.**
  - Vue Pro R: uncooled VOx, 7.5–13.5 µm, 30 Hz (7.5–9 Hz export versions), absolute accuracy ±5 °C or 5% **[S: datasheet]**. NETD of this class is typically below 50 mK; a 640/19 mm drone camera is quoted at 50 mK **[S: Martinetti 2025]**.
  - FLIR Vue Pro 640 (non-radiometric): about ±0.5 °C in a stable lab, but **about ±5 °C in flight**. This comes from non-linear dependence on sensor temperature, wind and drift. Internal NUC "could not sufficiently correct" this, and **prominent vignetting** appeared under all conditions **[S: Kelly et al. 2019, "Challenges and best practices for deriving temperature data from an uncalibrated UAV thermal infrared camera", Remote Sens. 11:567, https://doi.org/10.3390/rs11050567]**.
- **Blur.** [I] With a diffraction-limited f/1.25 lens at λ = 10 µm, the Airy disc diameter is 2.44 λN ≈ 30 µm, about 1.8 pixels of 17 µm. Add pixel aperture and optical aberrations, and the PSF FWHM is about 1.5–2 native pixels. Microbolometer thermal time constants of about 8–12 ms add **motion smear** along the flight direction: at 5 m/s that is about 5 cm, or 4 native pixels at 5 m altitude. A 6 cm AP mine at ≥10 m is therefore close to a point source, with peak contrast reduced by roughly 2–4×.
- **FFC.** The shutter closes for about **0.5 s** and the last frame is **frozen**. FFC triggers on elapsed time (for example 3600 frames, about 2 min at 30 Hz) or a change in camera temperature (0.5–1 °C). The radiometric offset jumps at each FFC **[S: FLIR Tau 2 manuals / FLIR knowledge base "What is FFC"]**. [I] Expect duplicated frames and step changes in gain/offset between consecutive frames. Expect offset drift between FFCs, and a centre-bright or edge-dark vignette of about 1–3 K that the NUC does not remove.
- **AGC.** FLIR cores use **plateau histogram equalization**: the mapping from 14/16 bit to 8 bit is the cumulative histogram, with each bin clipped at a "plateau" (Boson default 7%). Other controls are a **Max Gain** limit on slope, **Linear Percent**, **tail rejection**, ITT midpoint, **damping** (temporal smoothing) and **DDE**, a high-pass detail boost **[S: FLIR "Camera Adjustments Boson" application note r221, https://groupgets-files.s3.amazonaws.com/boson/documents/FLIR_Camera_Adjustments_Boson_r221.pdf]**. Consequences:
  - The display is a **monotone but non-linear, scene-dependent** map of radiance.
  - Large uniform areas (green lawn) get many grey levels. Rare hot pixels (mines, markers) get compressed into the top levels.
  - DDE produces **halo/overshoot rings** around small hot objects.
  - So after inverting the palette you recover a per-frame monotone transform of temperature, not kelvin.
- **Palettes.** WhiteHot is a linear grey ramp, low = black. BlackHot is its inverse. Ironbow/"Iron" runs black → navy → purple → magenta → red → orange → yellow → white.
  - Partial ground-truth values from a FLIR-style 433-entry Ironbow table: index 0 = (0,0,10), 30 = (12,0,116), 66 = (74,0,150), 110 = (138,0,157), about 115 = (147,0,156) **[S: MickTheMechanic/FLIR-style-thermal-color-palettes, IRONBOW.c, via search excerpt; file not accessible]**.
  - A common analytic approximation, with x ∈ [0,1], is R = 255√x, G = 255x³, B = 255·max(0, sin 2πx). It gives (0,0,0), (128,4,255) at 0.25, (180,32,0) at 0.5, (221,108,0) at 0.75 and (255,255,255) at 1 **[S: Sentinel-Hub "thermal-iron" script, https://custom-scripts.sentinel-hub.com/custom-scripts/landsat-8/thermal-iron/]**.
  - [I] Real FLIR Ironbow is not exactly this. Key properties for inversion: R rises monotonically, B peaks around 0.3–0.4 then falls to 0 and returns near white, and G is near 0 until about 0.5. Hue is therefore informative for x < 0.6 and the G channel for x > 0.5. Fit the palette curve empirically from the frames, by sampling the 3D colour locus, rather than trusting a reference table.
- **JPEG.** [I] The 4:2:0 chroma subsampling in JPEG blurs hue at a 2-pixel scale. This damages palette inversion at exactly the scale of AP mines, so use luminance-weighted inversion. 8×8 block artefacts are visible in flat lawn regions.
- **Alpha-fusion.** [I] If frames are AMLID fusion levels 0 < α < 1, then pixel = (1−α)·RGB + α·Palette(T). The palette is only invertible after subtracting the RGB layer. Check that the "LWIR" frames are α = 1.

## 6. Published U.S. drone RGB+LWIR mine test fields

- **AMLID (Leavenworth, KS).** See §0. The papers do **not** describe the mine layout, spacing, GCPs or reference panels, beyond "ground markers" used for registration **[S]**.
  - [I] Annotation counts of 14,905 instances in 120 test images give about 124 instances per image. With only 21 physical mines, this implies **multiple copies or repeated layouts**, or that the count includes all fusion levels.
  - [I] Hand-laid test fields are usually rows or grids at a few metres' spacing. Expect regular spacing and possibly stakes or flags.
- **Binghamton group (de Smet, Nikulin, Baur).**
  - Nikulin et al. 2018: 18 PFM-1s plus aluminium KSF-1 casings scattered randomly in an ellipse about 8–10 × 18–20 m, in a former parking lot with low grass and rubble. Vue Pro R 640/13 mm at about 10 m; 28 flights around sunrise and sunset.
    - Results: 84.6% sensitivity from four early-morning flights (06:30–07:15) with 9 false positives. **Rocks were the main false-alarm source.**
    - The mines are "easiest to detect in fine-grain environments like sand, silt, or clay in the absence of vegetation"; the method has "limited potential … in areas of dense vegetation" **[S]**.
  - De Smet & Nikulin 2018, "Catching 'butterflies' in the morning", The Leading Edge 37(5):367, doi:10.1190/tle37050367.1 **[S, title/summary]**.
  - Baur et al. 2020, "Applying deep learning to automate UAV-based detection of scatterable landmines", Remote Sens. 12:859, used multispectral RGB/NIR **[S]**.
- **Oklahoma State CENFEX seeded field (Pawnee, OK)** **[S: Baur, Steinberg, Frucci et al. 2023, "An accessible seeded field for humanitarian mine action research", J. Conventional Weapons Destruction 27(3), https://www.jmu.edu/news/cisr/2023/10/273/01-273-baur.shtml]**:
  - 143 items in a **grid of 6 columns (A–F, 2 m apart) × 25 rows (1.5 m apart)**, 10 × 40 m. The permanent site is 10 × 25 m with 1 m rows.
  - **6 GCPs** (4 corners, 2 interior), **wooden popsicle-stick markers**, and an instrument verification strip.
  - Items include AP and AT mines (M12A1, VS-1.6, PFM-1), clutter (phones, aluminium cans, copper pipe, shrapnel) and **backfilled control holes**. Bare soil became weedy within about 3 months.
  - Sensors: thermal, RGB, multispectral, hyperspectral, LiDAR, GPR and magnetometry. Hyperspectral was flown at about 20.6 m (arXiv:2510.02700). A 2026 comparative paper (Remote Sens. 18:2182) lists thermal as useful for "surface ordnance", "freshly disturbed earth" and "surface ordnance at night" **[S, via search excerpts]**.
- [I] No Kansas State paper beyond AMLID was found.

## 7. False-alarm sources

**Sourced.**
- Rocks: the dominant false alarm in Nikulin 2018.
- Cans, rocks, dummy holes, tiles and glass: Janssen found these **visible all 24 h with contrasts of 1–7 °C**, comparable to mines.
- Backfilled holes and disturbed soil: visible in thermal (CENFEX).
- Metal clutter and aluminium (cold-looking): CENFEX and Nikulin.
- Ground markers: AMLID.
- Long cast shadows (pre-sunset) and crossovers: AMLID.
- Vegetation occlusion: Martinetti 2025.

**Inferred** [I]:
- **Bare-soil patches.** Hot at May noon, blob-like and 0.3–2 m across. The main confounder at May noon.
- **Tyre tracks and footpaths.** Compacted, flattened grass gives linear warm features by day.
- **Animal burrows and holes.** Warm at night and cool by day, the cavity acting as a pseudo-blackbody.
- **Dung and anthills.**
- **GCP targets and reference panels.** High-contrast squares; aluminium or white panels read cold or reflect sky.
- **Flags, stakes and their shadows.**
- **People and vehicles.** About 30–34 °C skin and hot engines; they saturate the AGC.
- **The drone's own shadow** at low altitude.
- **Camera artefacts.** FFC frozen frames, vignetting, DDE halos, and JPEG blocks.

---

## Implications for a physical image model

1. **Native thermal scale.** For the Vue Pro R 336/6.8 mm, one native pixel covers about **0.25 cm per metre of altitude**: 1.2/2.4/3.6/4.8 cm at 5/10/15/20 m. A 30 cm AT mine spans about **24/12/8/6** native pixels. A 6–12 cm AP mine spans about **5–10 / 2.4–5 / 1.6–3.2 / 1.2–2.4** native pixels [I].
2. **640 × 512 frame scale.** If the frame covers the thermal FOV, multiply these by about 1.9. A 30 cm AT mine then has a diameter of about **46/23/15/11 px**, and an AP mine about **9–18 / 4.6–9 / 3–6 / 2.3–4.6 px**. Calibrate the scale against AT mines of known 30–33 cm size [I].
3. **Effective thermal resolution in frame pixels.** Upsampling plus a PSF of about 1.5–2 native pixels gives a **thermal blur σ ≈ 1.3–1.8 frame px**. Scale-space detectors therefore need σ_min ≈ 1.5–2 px. **AP mines at ≥15 m are sub-resolution in LWIR**: amplitude is attenuated, and only RGB can carry shape [I].
4. **Shape prior.** Use discs for nearly all mines. The M19 is a 33 cm square, and VS-HCT2 and PP-Mi-Na 1 are squarish. The disc radius distribution is bimodal: AP 3–6 cm, AT 10–17 cm. Few objects fall between 13 and 20 cm, except MON-100, MON-50 and the TC/2.4 at 20 cm [S-ref/I].
5. **Model the thermal blob as a top plus a rim.** The top of the mine can differ from its sides and shadow by as much as it differs from the background (Janssen 1996). Model the template as a disc (top) plus an annulus (side or shadow) that may have the opposite sign, oriented away from the sun in the morning and afternoon [S/I].
6. **Expected sign, January (dry grass, cold or frozen soil)** [I, from AMLID observations, Janssen and Nikulin]:
   - **Post-sunrise:** either sign. Dry thatch warms fastest. Small plastic AP mines start colder than ground (Nikulin), while frost-covered thatch may still be colder than AT bodies. Expect low contrast with mixed polarity.
   - **Noon:** **mines warmer** than cold dormant ground (AMLID: best LWIR stability, "bright spots").
   - **Pre-sunset:** **crossover** and long shadows. Weakest, polarity-ambiguous LWIR; AMLID's worst January condition.
7. **Expected sign, May (green grass, ground 21–34 °C)** [I]:
   - **Post-sunrise:** dew-cooled grass versus mines that are still cool or warming. Moderate contrast, which can be either sign. Detectors did best in May mornings.
   - **Noon:** sunlit mine tops are likely **warmer** than green grass at about 27 °C, but **bare soil is equally hot**, so the background is bimodal. AMLID reports this as its worst LWIR condition, attributed to "crossover".
   - **Pre-sunset:** mines are still warm against cooling grass, with long shadows.
   - The operator should **never hard-code polarity**. Use |ΔT| or a two-sided test.
8. **Metal versus plastic.** Painted metal (ε ≈ 0.9) looks like plastic but equilibrates faster, giving lower contrast away from the sun-driven peak. Any **bare or shiny metal** (ε < 0.3) reads **cold by sky reflection (sky −20 to −40 °C)** and its polarity is opposite to the sun-heated plastic. A "cold, sharp-edged disc" is a valid mine hypothesis too [S/I].
9. **Contrast magnitude budget.** Expect true contrasts of about 1–5 K, and up to about 10 K for sunlit plastic tops on cool green grass. Background texture runs about 0.5 K rms on green lawn and 1–3 K on dry thatch. Bare-soil and grass step edges run 5–10 K in May. Expected LWIR SNR is therefore much higher in May on lawn than on January thatch, except where soil patches intervene [I].
10. **Palette and AGC inversion yields only a monotone per-frame transform.**
    - Invert the palette by nearest point on an empirically fitted colour curve, with JPEG chroma handled at 2 px.
    - Then work in **rank or robust z-score per frame**, not in kelvin.
    - Expect hot outliers to be compressed into the top of the range (plateau equalization), and expect DDE halos.
    - Statistics are not comparable across frames unless re-normalised per frame [S/I].
11. **Low-frequency nuisance field.** Remove vignetting (about 1–3 K, centre versus edge) and inter-FFC drift with a large-scale (≥ 10× AT diameter) background estimate, such as a median or morphological opening. Flag and drop **duplicated FFC-frozen frames** [S/I].
12. **RGB model.** Mines are mostly olive, sand or black discs with specular highlights and a cast shadow, especially in afternoon frames. RGB resolution in the registered frame is about 1 px per frame pixel, with barrel distortion and resolution loss towards the edges (RunCam 145°).
    - January dry, tan grass gives low colour contrast for sand-coloured mines but high contrast for olive and black ones.
    - May green grass gives high contrast for sand and black mines, low for olive ones, and **taller grass partially occludes AP mines**.
    - [I] Registration is imperfect. Expect **misalignment of a few pixels**, varying with altitude because of parallax, between the RGB and LWIR peaks.
13. **Clutter priors.** Rocks, holes, cans, markers and stakes, GCPs, bare patches and tracks all produce mine-like LWIR blobs of 1–7 K (Janssen). Discriminate them with size consistent with GSD, disc shape, RGB colour/texture, and agreement between modalities. Regular inter-mine spacing on a grid, if present, is a strong prior worth estimating [S/I].
14. **What changes from January (development) to May (test)** [I]:
    - The background mean rises by about 20–30 K.
    - Grass becomes uniform and cool, while soil patches become hot, so the histogram is bimodal.
    - The sun is higher: about 70° at noon versus 30°, giving shorter shadows at noon.
    - Contrast sign at a given time of day may flip, especially post-sunrise.
    - Vegetation is taller and occludes AP mines.
    - RGB hue changes from tan to green.
    - Thresholds tuned on January LWIR intensity or polarity will not transfer. Tune instead on **scale-normalised, sign-agnostic, per-frame-standardised** features, and use relative RGB colour difference from the local background rather than absolute hue.
15. **Altitude-dependent fusion weight.** At 5–10 m both modalities resolve AT and AP mines. At 15–20 m LWIR resolves only AT mines, so AP evidence must come mostly from RGB. AMLID's best results came from RGB-dominant fusion at all heights [S/I].
