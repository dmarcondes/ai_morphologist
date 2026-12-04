# S2-D — Literature notes for the MAY test frames (fills gaps in S1_literature.md)

Scope: ~38 searches/fetches, 2026-11-28. I searched for the phenomenon only. I opened no dataset repository, data page, image archive or annotation file, and I did not open the AMLID paper. One search snippet summarised AMLID's annotation QC. I deliberately leave it out of these notes.

Provenance tags:
- **[OPENED]**: I read the source text; local text copies are in /tmp/S2/D/*.txt.
- **[SNIPPET]**: search-engine summary only.
- **[RECALL]**: memory or general physics, unverified.
- **[COMPUTED]**: my own calculation. The scripts are /tmp/S2/D/eb.py and an inline gap-fraction calculation.

S1 already covers these topics and they are not repeated here: Janssen 1996, S-NPA, Melton (diurnal timing), the Vue Pro manual palette/SSO/DDE ranges, GSD tables, sun elevations, mine dimensions and doctrinal layouts.

## Sources (new)

| Tag | Reference | URL |
|---|---|---|
| **B-App** [OPENED] | FLIR, "FLIR Camera Adjustments, <9 Hz Boson Application Note", doc 102-2013-100-01 Rev100, Oct 2016 | https://www.elimec.co.il/_Uploads/dbsAttachedFiles/FLIRCamera.pdf |
| **B-App2** [OPENED] | FLIR, "FLIR Camera Adjustments, Boson" r221 (same text; Plateau default 7%, DDE default) | https://groupgets-files.s3.amazonaws.com/boson/documents/FLIR_Camera_Adjustments_Boson_r221.pdf |
| **TN-DDE** [OPENED] | FLIR Commercial Vision Systems, "Digital Detail Enhancement (DDE)", Technical Note TN_0003 | http://www.flirmedia.com/MMC/CVS/Tech_Notes/TN_0003_EN.pdf |
| **Tau-Spec / Tau-IDD** [SNIPPET] | FLIR Tau 2 Product Specification (2013); Tau 2/Quark Software IDD | http://prodfc989.pic34.websiteonline.cn/upload/FLIR_Tau2_Product_Spec.pdf ; http://prodfc989.pic34.websiteonline.cn/upload/FLIR_Tau2_Quark_Software_IDD.pdf |
| **LWIR-AN** [SNIPPET] | FLIR "LWIR Application Note" (manualslib copy; pages beyond 5 and 18–19 not readable) | https://www.manualslib.com/manual/1257027/Flir-Lwir.html |
| **Mart** [OPENED] | Martinetti, Oregan, Shah, Jaunarajs, Askes, Nex (2025), "Humanitarian demining: comparing diurnal landmine thermal detection simulations with real field tests", Univ. Twente preprint | https://www.utwente.nl/en/et/dpm/chair/ms/HE/Research/Projects/Demining/materiale/martinetti-et-al-2025-landmine-detection-revision-rel4.pdf |
| **Pim** [OPENED] | Pimenta, J. L., "Identification of landmines in thermal infrared images", extended abstract, Academia Militar / IST Lisboa (MSc, n.d.) | https://fenix.tecnico.ulisboa.pt/downloadFile/1126295043834673/Extended%20Abstract_final1.pdf |
| **Mel** [OPENED, re-read for annotation, flags, vegetation] | Melton, Kelton et al. (2026), arXiv 2609.01738 | https://arxiv.org/abs/2609.01738 |
| **Baur24** [OPENED abstract via Semantic Scholar API; body SNIPPET, MDPI returned 403] | Baur, Dewey, Steinberg, Nitsche (2024), "Modeling the Effect of Vegetation Coverage on UAV-Based Object Detection: A Study in the Minefield Environment", *Remote Sens.* 16(12):2046, doi 10.3390/rs16122046 | https://www.mdpi.com/2072-4292/16/12/2046 |
| **Baur26** [OPENED abstract; body SNIPPET] | Baur, Lekhak, Steinberg, Nikulin, de Smet, … Frucci (2026), "A Comparative Evaluation of UAV-Based Remote Sensing and Geophysical Techniques for Landmine Detection on a Seeded Minefield", *Remote Sens.* 18(13):2182, doi 10.3390/rs18132182 | https://www.mdpi.com/2072-4292/18/13/2182 |
| **BN25** [SNIPPET] | Baur & Nitsche (2025), "A False-Positive-Centric Framework for Object Detection Disambiguation", *Remote Sens.* 17(14):2429, doi 10.3390/rs17142429 | https://doi.org/10.3390/rs17142429 |
| **Baur20** [SNIPPET] | Baur, Steinberg, Nikulin, Chiu, de Smet (2020), *Remote Sens.* 12(5):859 | https://doi.org/10.3390/rs12050859 |
| **Agro21** [SNIPPET] | "Hybrid Bermudagrass and Tall Fescue Turfgrass Irrigation in Central California: II. NDVI, CWSI, canopy temperature", *Agronomy* 11(9):1733 (2021) | https://doi.org/10.3390/agronomy11091733 |
| **AlFaraj** [SNIPPET] | Al-Faraj et al. (2001), "A crop water stress index for tall fescue irrigation decision-making", *Agric. Water Manage.* | https://www.researchgate.net/publication/223932859 |
| **Land25 / Land22** [SNIPPET] | *Land* 14(1):194 (2025), Athens heatwave green space; *Land* 11(11):2042 (2022) | https://doi.org/10.3390/land14010194 ; https://www.mdpi.com/2073-445x/11/11/2042 |
| **PSU** [SNIPPET] | Penn State SSRC, "Surface Temperature of Synthetic Turf" | https://plantscience.psu.edu/research/centers/ssrc/documents/temperature.pdf |
| **WSEAS24** [SNIPPET] | "Surface Temperature Experienced and Irrigation Effects on Artificial Turf", WSEAS Trans. Env. Dev. (2024) | https://wseas.com/journals/ead/2024/a405115-007(2024).pdf |
| **Knapp** [SNIPPET] | Knapp (1984), standing dead and *Andropogon gerardii* leaf temperature, Konza Prairie; via Konza LTER / Illinois DNR review | https://lter.konza.ksu.edu/publications/files/LTERIIIonline.pdf |
| **Still21** [SNIPPET] | Still et al. (2021), "Imaging canopy temperature: shedding (thermal) light on ecosystem processes", *New Phytol.* | https://www.fs.usda.gov/pnw/pubs/journals/pnw_2021_still001.pdf |
| **Dew22** [SNIPPET] | "Dew Evaporation Amount and Its Influencing Factors in an Urban Ecosystem in Northeastern China", *Water* 14(15):2428 (2022) | https://www.mdpi.com/2073-4441/14/15/2428 |
| **AFM18** [SNIPPET] | Agric. For. Meteorol. (2018), dew in leaf energy balance (Berkeley-hosted PDF) | https://ce.berkeley.edu/sites/default/files/assets/users/thompson/1-s2.0-S0168192318301679-main.pdf |
| **MUext / KSU** [SNIPPET] | Univ. Missouri Extension G4672 "Smooth Bromegrass"; K-State C402 "Smooth Brome Production and Utilization"; K-State eUpdate 14 May 2026 | https://extension.missouri.edu/publications/g4672 ; https://bookstore.ksre.ksu.edu/pubs/smooth-brome-production-and-utilization_C402.pdf ; https://www.agronomy.k-state.edu/eupdates/2026/issue-1103-may-14/quickly-maturing-cool-season-forages.html |
| **VTfes** [SNIPPET] | Virginia Tech thesis, "Leaf area index, light penetration, and carbohydrate reserves during growth of Kentucky 31 tall fescue" | https://vtechworks.lib.vt.edu/items/b67f23d4-a279-4012-a16e-4c743b6fb763 |
| **Woeb / VARI** [SNIPPET] | Woebbecke et al. (1995) *Trans. ASAE* 38:259; Tian & Slaughter (1998); Gitelson et al. (2002); cover-crop Otsu thresholds, *Agron. J.* doi 10.1002/agj2.21657 | https://acsess.onlinelibrary.wiley.com/doi/10.1002/agj2.21657 |
| **DTIC-camo** [SNIPPET] | "Formulating infrared coatings for defence applications", DTIC AD-A267555 | https://apps.dtic.mil/sti/tr/pdf/ADA267555.pdf |
| **NatCom25** [SNIPPET] | Nature Communications (2025), "Digital camouflage encompassing optical hyperspectra and thermal infrared…" | https://www.nature.com/articles/s41467-025-63563-3 |
| **AITOD** [SNIPPET] | Xu et al. (2022), NWD + AI-TOD-v2, *ISPRS J.*, arXiv 2206.13996; Zhu et al. (2024), arXiv 2401.08056 | https://arxiv.org/abs/2206.13996 ; https://arxiv.org/abs/2401.08056 |
| **GCP** [SNIPPET] | Tuscany vineyard thermal UAV, *IJGI* 8(2):87 (doi 10.3390/IJGI8020087); "Practical Guidelines for UAV Mapping Flights with Snapshot Sensors", *Remote Sens.* 17(4):606 (2025); ISPRS Archives XXXIX-B6-111 (2012) | https://doi.org/10.3390/IJGI8020087 ; https://www.mdpi.com/2072-4292/17/4/606 |
| **APG** [SNIPPET] | ATC/DTIC Standardized UXO Technology Demonstration Site scoring records (e.g., ADA439040, ADA474960) | https://apps.dtic.mil/sti/tr/pdf/ADA474960.pdf |
| **RIT** [SNIPPET] | RIT, "Surface and Buried Landmine Scene Generation and Validation…" | https://repository.rit.edu/cgi/viewcontent.cgi?article=1852&context=article |
| **Glint** [SNIPPET] | "Automatic Hotspot and Sun Glint Detection in UAV Multispectral Images", *Sensors* 2017 (PMC5677353) | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5677353/ |

---

## 1. Thermal contrast on green grass in late spring by day

### Canopy temperature of green cool-season grass relative to air (Tc − Ta)

**Tall fescue, well watered (Agro21) [SNIPPET]**
- Central California, Fluke IR thermometer.
- Tc − Ta ranged from −7.1 to +5.2 C in 2018 and from −0.6 to +7.9 C in 2019.
- CWSI of the well-watered plots was about 0 ± 0.1.
- California VPD is much higher than in Kansas in May, so the negative end of this range is less likely in Kansas.

**Tall fescue CWSI (AlFaraj) [SNIPPET]**
- Tc of well-watered plants falls about 2.42 C per 1 kPa of VPD.
- Tc rises about 0.6 C per +100 W/m² of irradiance.
- Tc − Ta grows as the soil dries.

**Implication for Kansas, mid-May (VPD about 1–2 kPa, clear noon) [RECALL + derived]**
- Transpiring fescue, brome or bluegrass canopy: Ta −2 to +3 C.
- Water-stressed or senescent patches: Ta +5 to +10 C.

**Comparison with warm-season grasses (AgWM 2024) [SNIPPET]**
- Within 2 h of noon, Tc − Ta was +6.2 C for buffalograss and +1.1 C for St Augustine grass.

**Grass versus bare soil in sun**
- Athens heatwave (Land25) [SNIPPET]: dry bare soil 64.1 C at noon (+23.9 C above air) vs grass 38.3 C (below air).
- Attica (Land22) [SNIPPET]: dry soil 50.0 C (+10.8 C over near-surface air) vs grass 38.0 C (−3.7 C); soil minus grass ≈ 12 C.
- **Bare dry soil therefore runs 10–25 K above a green canopy at clear-sky noon.**
- This matches the Kansas May table in S1: "ground" 33.5 C vs air 27.4 C at noon. Its "ground" probably mixes soil and canopy.

**Dead litter and standing dead (Knapp, Konza, Kansas) [SNIPPET]**
- Under unburned standing dead, leaf temperature reached 41.5 C, i.e. +7.9 C above air, vs +4.0 C on burned plots. The largest unburned-minus-burned difference was 9.5 C.
- Litter is a low-inertia, non-transpiring layer. In sun it runs [RECALL] about Ta +10 to +20 K at noon, between green canopy and dry soil.
- A May sward with last year's thatch underneath is therefore a mix of three thermal classes: green blades (about Ta), sunlit thatch or straw (Ta +10–20), and soil gaps (Ta +10–25).

**Spatial variability at cm–dm scale**
- No grass-specific value in K was found.
- Still21 [SNIPPET]: sunlit leaves are 5–10 C warmer than shaded leaves (Doughty & Goulden 2008). Within-canopy distributions are right-skewed, and the hot tail comes from sunlit soil and dead material.
- The RIT grass-canopy background-signature work [SNIPPET] attributes the main variance to sunlit vs shaded foliage elements.
- Expected at 1–5 cm GSD [RECALL]: per-pixel σ about 1–3 K in a dense green sward, and 3–8 K where thatch or soil shows through. Each pixel is a mixture.

### Objects in the sun on the same grass

**Published measurements**
- Synthetic turf (PSU, WSEAS24) [SNIPPET]: thin plastic fibres and black rubber reach 20–30 C above natural grass; peak 71.6 C, i.e. 31.8 C above natural grass, at 779 W/m².
- Black rubber infill: 156–171 F (69–77 C).

**Energy balance for a sunlit horizontal top, insulated beneath, steady state [COMPUTED]**
- Inputs: Ta 23/27.5/27/25 C at 09:30/noon/16:00/18:30; clear sky with Tsky = Ta − 20 K; ε 0.93; combined coefficient h = 5 W/m²K (calm) or 12 W/m²K (about 2–3 m/s wind).

| Local time (CDT) | Horizontal sun | Top minus air, α 0.9 (black/dark OD) | Top minus air, α 0.7 (sand/light) |
|---|---|---|---|
| 09:30 | ≈580 W/m² | +23 to +37 K | +17 to +27 K |
| noon | ≈970 W/m² | +40 to +60 K | +31 to +47 K |
| 16:00 | ≈750 W/m² | +31 to +47 K | +23 to +36 K |
| 18:30 | ≈290 W/m² | +9 to +15 K | +6 to +9 K |

- These are upper bounds. Real mines conduct heat into the body and the bed, and their sides are partly shaded.
- Janssen's plastic AT mines peaked at about +12.5 C contact contrast vs sand (S1).
- Realistic expectation: **object top − green canopy ≈ +5 to +15 K at mid-morning, +10 to +30 K at noon, +8 to +25 K in mid-afternoon, falling to about 0 near and after sunset.** [COMPUTED/RECALL]
- The sign is robustly positive by day on green grass. That is the reverse of the sand case in S1/Janssen, where hot sand made mines negative by mid-afternoon.
- Bare soil and thatch reach similar or higher temperatures and are the main false alarms.

**Metals**
- Painted steel (ε ≈ 0.9) behaves like the plastic but with lag (below).
- Bare or polished aluminium tops reflect cold sky (ε 0.05–0.1). They read **cold** in LWIR even when physically hot.

**Lag of massive bodies (lumped time constant τ = m·c/(h·A); diurnal phase lag ≈ τ when ωτ is small) [COMPUTED]**

| Body | τ and lag |
|---|---|
| Steel AT with filler, about 9 kg (TM-62M-like) | 45–90 min |
| Hollow inert steel AT, about 3 kg | 6–12 min |
| Inert plastic AT, about 2 kg | 15–30 min |
| PMN-sized, 0.6 kg | 20–45 min |
| Small plastic AP, 0.15 kg | 9–17 min |

- So a **filled** steel AT mine lags about 1–1.5 h: cooler than the canopy in the first 1–2 h after sunrise, and warmer than the canopy after sunset and into the evening.
- Hollow or plaster-filled inert bodies lag only minutes. S-Mel warns inert items differ thermally from live ones.
- The top skin of any body responds faster than its bulk, so the top will be warm by mid-morning even on a heavy mine. [RECALL]

**Published field observations of surface objects on vegetation by time of day**
- Mart [OPENED] (Twente, 52 N, summer; paraffin-filled PLA PFM-1/TS-50 and a TM-62 replica, 1–5 m AGL, 640×512 camera, 19 mm lens):
  - "Exposed landmines of all tested types were visible to the thermal cameras at any time throughout the day."
  - "the optimum time is tied to the sun's radiation striking the surface directly above the object."
  - In medium (≤ about 0.5 m) and high (≤ about 1 m) grass "the surface mines could be considered fully obscured".
  - "The presence of surface vegetation severely limits the likelihood of detection."
  - Objects were laid in a straight line, 1.5 m apart.
- Pim [OPENED] (Portugal, outdoor test fields, morning vs afternoon):
  - The afternoon gave the widest temperature range, but "the areas without vegetation had an even higher thermal signature, which overshadowed the mine's already low thermal signatures".
  - "even with short vegetation it is common for the heat signature of some landmines to not be detected".
  - One surface mine under vegetation was found only because the camouflaging vegetation differed from its surroundings.
- Mel [OPENED]:
  - Tennessee June campaign at 15 m, evening flights 17:00–20:00, but on gravel and landscape materials, not grass.
  - "Tall vegetation appeared to change temperature more quickly than short grass or bare ground."
- RIT [SNIPPET]: one cited study saw the contrast of the same surface mine invert between a rocky-soil background and a compost background at the same hour. The background type controls the sign.
- Baur20 [SNIPPET]: in grass, PFM-1 was distinguishable in RGB, green, red, thermal and NDVI, and not in red-edge or NIR.
- **No published mine-on-green-grass contrast in degrees by time of day was found.**

## 2. Dew on May mornings

**Persistence on grass**
- Dew22 [SNIPPET], leaf-wetness sensors: dew "completely lost through evaporation 4 h after sunrise"; the evaporation period runs from 30 min before sunrise to 3–5 h after.
- AFM18 [SNIPPET]: pre-dawn dew "can last up to 6 hours after sunrise".
- Extension and turf sources [SNIPPET]: 1–2 h after direct sun on clear still mornings, 2–5 h typical. Dense or tall swards and shaded patches dry last.
- Kansas mid-May sunrise is about 06:10 CDT (S1). **Expect wet canopy until about 08:00–10:00 CDT; morning frames are likely taken with dew present.**

**Effect on LWIR**
- Wetting raises leaf emissivity from about 0.96 to 0.98 [SNIPPET, López et al. 2012 via review]. Water ε is about 0.97–0.98.
- Evaporation keeps wet leaves near the wet-bulb or dew-point temperature. A modelling study gave a wet canopy 1.5 C cooler than a dry one [SNIPPET].
- Net effect: a uniformly cool, low-variance background until dry-off, with dry patches warming first. [RECALL]

**Objects**
- Poor-conducting, sky-exposed non-metal surfaces (painted car roofs, plastic) collect dew as readily as grass. Shiny bare metal (low ε) collects little because it radiates poorly (Wikipedia/Dew summaries) [SNIPPET].
- A dewed plastic or painted mine top is pinned near the canopy temperature until it dries, which lowers early-morning contrast. [RECALL]
- Low-mass dark tops in direct sun dry within roughly 10–40 min of direct sun and then jump warm, while the canopy stays wet longer. [RECALL; consistent with S-Mel's "30–60 min after sunrise" window]
- Dew on bare aluminium raises its effective emissivity. Ironically it then reads warmer and less "cold" than when dry. [RECALL, consistent with "plastic emissivity rises when wet" SNIPPET]

**Visible effect [RECALL]**
- Dew darkens diffuse reflectance a little, mainly through loss of scattering at dry leaf hairs and wax.
- Droplets produce many sub-pixel specular glints. At low morning sun (elevation 10–35 deg) the glints concentrate in the forward-scatter direction, i.e. toward the sun side of the frame.
- Wet glossy plastic or painted tops give a stronger, larger specular highlight than dry ones.

## 3. FLIR AGC and the display of small hot objects

Source: B-App [OPENED], Boson, the same AGC family as Tau 2/Vue. The Tau 2 parameter names (Plateau, Max Gain, ITT midpoint, ACE, SSO = "Linear Percent", Tail Rejection, DDE, ROI) match.

**Plateau equalisation**
- The mapping function is the cumulative (clipped) histogram.
- Quote: "an image with 60% sky will devote 60% of the available 8 bit shades to the sky".
- Plateau value = the bin cap, as a fraction of ROI pixels. Default 7–8% on Boson; 150 or 250 (counts) on Tau 2 per Tau-IDD / LWIR-AN [SNIPPET].

**Small hot objects**
- Quote: "setting Linear Percent to zero will display the stove only slightly brighter than the human because no 8-bit grayshades are dedicated to the empty portion of the histogram between the two."
- So **a small hot object above a large hot mode (bare soil) is compressed into one or a few grey levels just above that mode. Its contrast against the soil is not proportional to ΔT.**
- With SSO/Linear Percent above 0, "the radiometric aspects of an image are better preserved (i.e. the difference in gray shades between two objects is more representative of the difference in temperature)". The isolated hot spike is "mapped further away".

**Tail rejection**
- Quote: "The scene outliers which comprise the histogram tails are consequently mapped to either the minimum or maximum grayshade (0 or 255)… a small cold object or small hot object in the scene may appear completely washed out (no variation in grayshades)." FLIR recommends below 1%.
- With a few-pixel target in a 336×256 frame (86,016 px), even 0.1% tail rejection (86 px) saturates a small target to 255, or to the Ironbow white end.

**Rank order** [derived from B-App]
- The transfer function is monotonic non-decreasing (cumulative histogram, linear blend, ACE gamma). Rank order of the pre-DDE signal is preserved, with ties: many 14-bit values share one grey level, and saturated tails collapse.
- DDE then adds a gained high-pass component. That can locally break rank order between neighbouring pixels.

**Bimodal scenes (canopy mode + soil mode)**
- Quote: "large gap in the histogram due to the bimodal scene content"; plateau equalisation assigns no grey levels to the gap.
- Consequences:
  - The same object gets different display values in frames with different soil/canopy fractions.
  - An object hotter than the canopy but cooler than the soil sits in the empty gap and can be rendered at almost the same grey as the top of the canopy mode or the bottom of the soil mode.
  - Absolute display thresholds are invalid across frames. This extends S1's conclusion.

**Max Gain** caps the slope. In bland scenes (dewy morning canopy) it limits contrast stretch. In high-dynamic-range noon scenes it does not bind.

**DDE**
- B-App: an HP/LP split; DDE gains the HP part; "Detail Headroom" reserves top and bottom grey levels so the gained HP data does not "rail".
- TN-DDE [OPENED]: DDE "enhances all details equally, regardless of the temperature range… a small hot object against a cold background will have as clear details as the background"; HE alone made only the target in the dominant range visible.
- **No FLIR text mentions halos.** But high-pass gain (unsharp-mask type) produces overshoot by construction: a bright inner rim and a dark ring around a small hot blob, about one HP-kernel radius wide (a few px). [RECALL; the general unsharp-mask halo is documented in patent US 6173085, SNIPPET]
- Expect dark rings around hot mines on the Vue Pro default (DDE > 0) display, and a suppressed blob interior for objects smaller than the HP kernel.

**ROI**: the AGC statistics region. Content outside the ROI "will therefore not affect the AGC algorithm" (LWIR-AN p.18) [SNIPPET].

**IIR/damping**: a slow AGC update means a hot object entering the field adjusts the mapping only gradually. Consecutive frames from a moving drone carry temporal AGC memory. [SNIPPET: Tau-IDD/GUI]

## 4. Grass in May: height, density, occlusion and detection rates

**Height and stage**
- Smooth brome in Kansas/Missouri reaches early heading about mid-May (MUext, KSU) [SNIPPET]. Mature height is 38–91 cm (MO) or 46–122 cm (KS). Tall fescue is 46–122 cm. Spring production peaks May–early June.
- An unmown cool-season sward in mid-May therefore stands about **30–70 cm** with heads emerging.
- If mown in April or early May it would be about 10–20 cm [RECALL]. In early-maturing years (KSU 14 May 2026 eUpdate) leaf area and height are "limited".

**Leaf area index**
- No number was obtained. VTfes [SNIPPET]: tall fescue LAI drops at heading because lower leaves senesce and are shaded.
- Typical [RECALL]: LAI about 3–5 for an ungrazed vegetative/boot sward; about 2–3 for an occasionally mown or grazed one.
- A layer of dead leaves and thatch sits at the base.

**Occlusion of a low object from nadir [COMPUTED]**
- Model: Beer–Lambert gap fraction above the object top, P = exp(−0.5·LAI·(1 − h/H)), uniform foliage, spherical leaf angles.
- Erect grasses put most leaf area in the lower third, so real occlusion near the ground is higher than this.

| Sward | AP mine 3–6 cm high | AT mine 10–13 cm high |
|---|---|---|
| H = 15 cm, LAI 2 | 45–55% hidden | 12–28% hidden |
| H = 15 cm, LAI 4 | 70–80% hidden | 23–49% hidden |
| H = 30 cm, LAI 4 | about 80% hidden | 68–74% hidden |
| H = 50 cm, LAI 2–4 | 59–85% hidden | 52–80% hidden |

- Hand-placed objects usually rest on pressed or bent grass and thatch. That lifts them 1–3 cm and creates a ring of flattened blades: a local texture and lighter-colour cue in RGB, and a thermal-shadow cue (Mel) [RECALL + Mel].

**Detection versus cover**
- Baur24 [OPENED abstract; SNIPPET body]:
  - YOLOv8 PFM-1 recall vs percent occlusion is a sigmoid.
  - 0–20% foliar cover has "very little effect".
  - Real data follow the synthetic curve from 0 to 35% occlusion.
  - Occlusion is estimated from an SfM DSM (vegetation height and cover).
  - The curve is "model- and object-specific". Fitted parameters and the 50% point were not obtainable (MDPI 403).
- Baur26 [OPENED abstract + SNIPPET]:
  - 143-item seeded test site, 34 datasets.
  - RGB gave the highest surface detection rate, 94.8% (3.2% anomaly, 46.2% identifiable, 45.4% uniquely identifiable).
  - Detection "decreases along a sigmoid curve" with vegetation cover. LiDAR found 9.6% of visible items and 0% of vegetation-hidden ones.
  - Recommendation: fly about 1 m above the vegetation; taller vegetation forces higher flights, which "may preclude detection of most smaller explosive ordnance less than 1000 g".
- BN25 [SNIPPET], 12 m flights:
  - RGB beats thermal beats multispectral.
  - RGB reaches 100% identifiable-anomaly rate at **125 px on target**.
  - Thermal reaches 100% anomaly detection at **35 px on target** and 60% identification at **200 px**.
- Mart [OPENED]: surface mines in grass of ≤ 0.5 m and ≤ 1 m "fully obscured".
- Pim [OPENED]: missed heat signatures "even with short vegetation".
- **Reading for the Kansas May frames [COMPUTED with S1 GSD]:** on the 6.8 mm Vue Pro, an AT mine of 27–33 cm covers about 450–700 px at 5 m (above the 200 px identification level) but only about 23–35 px at 20 m (below the 35 px anomaly level). AP mines are below 35 px from about 5 m upward.

## 5. Visible appearance at high sun

**Colour of olive drab versus grass**
- Military green/olive-drab paints and plastics are specified to mimic vegetation (DTIC-camo, NatCom25) [SNIPPET].
- In the NIR, specifications require a red-edge rise (700–720 nm) and higher 700–900 nm than 600–690 nm reflectance. NatCom25 adds that standard paint and fabric references show a misaligned green peak, a red edge that misses specification, and an "excessively high" NIR plateau (metamerism).
- In RGB only [RECALL]:
  - Olive drab is a low-saturation, low-value yellow-green-brown (FS 34087 ≈ sRGB (85, 85, 60)). Its hue is close to dry or senescent grass and darker and less saturated than May leaves.
  - Sunlit May leaves have a chlorophyll green with g-chromaticity about 0.40–0.45, vs about 0.36–0.38 for olive drab.
  - So OD on green grass gives a modest luminance and saturation contrast. On thatch or dormant grass it nearly matches.
  - Sand/tan bodies contrast strongly with green grass.
  - Black bodies contrast in luminance but merge with deep shadow gaps in the sward.
  - Bright green plastic (some PFM-1, Type 72) can match leaves.

**Greenness indices**
- ExG = 2g − r − b on chromatic coordinates. Woebbecke 1995 [SNIPPET]: best separation of green plants from soil and residue.
- ExG with an Otsu threshold ≈ ExG−ExR with a threshold of 0; both about 0.87 segmentation score (Tian & Slaughter 1998) [SNIPPET].
- VARI = (G − R)/(G + R − B), usual threshold 0.
- Cover-crop Otsu thresholds: ExG ≈ 0.30, ExGR ≈ 0.20, GLI ≈ 0.16, VARI ≈ −0.26 [SNIPPET].
- Physics [RECALL]:
  - Soil, litter, sand, black and grey objects have ExG ≈ 0 or below.
  - Olive drab has ExG about 0.0–0.05, usually below the vegetation threshold.
  - Bright green paint or plastic can exceed it and be classed as vegetation.
  - In shadow, ExG becomes noisy (low denominators).
- **A greenness mask therefore removes canopy but keeps soil and thatch.** In May the remaining candidates are mostly bare-soil gaps, thatch, dung and stones, plus OD/sand/black mines. A green-plastic mine may be masked out along with the grass.

**Specular highlights [COMPUTED]**
- At May noon the sun zenith is 20.6 deg. A horizontal mirror-like top sends the sun into a nadir camera when the object is displaced toward the sun by H·tan(20.6°) = 0.38·H from nadir.
- That point lies inside the Vue thermal FOV (half-width tan 22.5° = 0.41·H) and well inside the 145 deg RunCam frame. Tops tilted ±10 deg glint across a broad band of the frame.
- At 09:00 (zenith 58 deg) the specular point is at 1.6·H: outside the thermal frame, near the RunCam edge.
- Domed or curved glossy plastic and painted rims always contain a facet with the right normal. That gives a small saturated highlight, a few px, on most glossy objects at noon.
- Only the general UAV sun-glint geometry is published (Glint, *Sensors* 2017) [SNIPPET]. There is nothing specific to mines.
- Matte, weathered or dusty bodies glint little. Dew-wet bodies glint strongly in the morning. [RECALL]

**Cast shadows**: about 0.38× object height at noon (S1), i.e. about 1–3 px. High sun removes the shadow cue.

## 6. How annotators decide

**Mel [OPENED]**
- Two authors did the labelling (Melton; Kelton, "data labeling").
- Thermal imagery was "manually reviewed and visible inert ordnance targets were labeled in CVAT".
- "ground truth was based on targets that could be identified in the images… the evaluation measures the detection of annotated and image visible targets rather than every item known to have been placed".
- So known-but-invisible items are simply absent from the labels.
- Red survey flags marked tall-grass items, and disturbed vegetation may have provided "contextual information".
- No agreement statistic is reported.

**AIU index (Baur26, BN25) [OPENED abstract/SNIPPET]**
- Human interpretation grades each target as anomaly / identifiable anomaly / unique identifiable anomaly.
- Pixels-on-target thresholds: RGB 100% identifiable at 125 px; thermal 100% anomaly at 35 px, 60% identification at 200 px.
- This is the closest published "minimum pixels for annotation" for mines.

**Prior knowledge of the layout**
- Baur20 [SNIPPET] on red-edge and NIR images of PFM-1 in low vegetation: mines were "too difficult to distinguish from noise without prior knowledge" of their location. That is direct evidence that layout knowledge drives labels at the margin.

**Tiny-object annotation in general (AITOD) [SNIPPET]**
- The original AI-TOD missed more than 50 thousand instances that relabelling with an expert-written manual recovered. The mean object size in AI-TOD-v2 is 12.7 px.
- Missed labels are the dominant noise type for tiny objects.
- A 5×8 px box shifted slightly drops IoU from 0.54 to 0.14.
- No inter-annotator kappa for tiny aerial objects was found.

**Thermal versus visible**
- Mel recommends collecting RGB and thermal together "so that thermal anomalies can be interpreted against visible surface conditions".
- Mel also observes that items hidden in RGB by vegetation can be "bright circular thermal anomalies".
- [RECALL] Annotators working mainly from RGB will under-label vegetation-hidden items that only show thermally, and vice versa.

## 7. Test-lane markers and reference targets

**Markers documented in the literature**
- Flags: red survey flags beside tall-grass items (Mel [OPENED]); a metallic pin-flag over a known point in APG blind-grid scoring records [SNIPPET].
- APG standardized UXO site [SNIPPET]:
  - Calibration lanes, a blind grid and an open field.
  - Blind grid of 400 cells on 0.2 ha, i.e. about 2.2 m cells [COMPUTED], with an item, clutter or nothing at each cell centre.
  - Demonstrators are given the grid coordinates.
- Linear layouts: Mart [OPENED], objects in a straight line 1.5 m apart, plus false targets (aluminium can, plastic bottle, glass bottle, rocks, sticks).
- S-NPA (S1): polished-aluminium and black squares of 5/10/15 cm.

**Thermal GCP practice (GCP) [SNIPPET]**
- 60×60 cm aluminium-foil panels with black sprayed triangles (foil ε 0.09).
- Foil/foam checkerboards.
- Aluminium sheets sized to about 6 px.
- Polished aluminium "pizza pans" (bright in RGB).
- Guideline: "dark plastic (warm) and aluminum foil (appearing cold)".
- Crumpled foil is also used as a reflected-temperature reference.
- A crowd-monitoring study found its detector fired on a heat signature around the GCPs.

**How markers look [RECALL + above]**
- Bare foil or aluminium: very cold (dark purple/black in Ironbow) under clear sky. Bright white or specular in RGB.
- Black plastic or painted panels: hot by day.
- Flag cloth on a wire stake: low mass, at about air temperature or warmer in sun. Too thin to resolve, but with a cast shadow.
- Orange cones and plastic stakes: hot by day in LWIR, strongly saturated colour in RGB.
- Tape measures and lane tapes: thin, warm, linear features.
- People, vehicles and equipment boxes nearby: hot.
- **Markers are hot or cold man-made blobs of mine-like size and are the prime false alarms in test-plot frames.** Under per-frame AGC, a cold foil target or a hot panel also shifts the grey levels of everything else.

---

## Most decision-relevant facts for May

1. Daytime sign on green grass is positive. Transpiring cool-season canopy stays near air (Tc − Ta ≈ −2..+3 K; well-watered tall fescue −7..+8 K in California) while sunlit dark plastic and painted tops run tens of K above air. Expect mine-minus-canopy ≈ +5–15 K at mid-morning, +10–30 K at noon, +8–25 K mid-afternoon. [SNIPPET Agro21/AlFaraj + COMPUTED]
2. Bare dry soil and sunlit thatch are as hot as or hotter than mines: dry soil 10–25 K above grass at clear noon. They are the dominant false alarms and can swamp the mine signal (Pim: afternoon bare patches "overshadowed" mines). [SNIPPET Land22/Land25; OPENED Pim]
3. Massive filled steel bodies lag about 45–90 min (τ = mc/hA). Hollow inert steel and plastic bodies lag only about 5–30 min. Morning-cold and evening-warm behaviour is expected only for filled heavy AT mines. [COMPUTED]
4. Dew is likely on May-morning frames: on grass until about 3–5 h after sunrise (≈08:00–10:00 CDT). Wet surfaces sit near wet-bulb temperature with ε ≈ 0.98, flattening contrast. Sunlit low-mass tops dry first and pop warm. Wet glossy tops and droplets glint in RGB. [SNIPPET Dew22/AFM18 + RECALL]
5. Plateau-equalised AGC compresses a small hot object above a big hot mode into a few grey levels just above that mode. No grey levels are given to empty histogram gaps. Any tail rejection saturates few-pixel targets to 255. The display value of the same mine therefore changes with the soil/canopy mix of each frame. [OPENED B-App]
6. Rank order survives the LUT, with ties and saturation; the LUT is monotonic. DDE's high-pass gain can break local order and create overshoot rings around small hot blobs. FLIR documents the HP gain and the "Detail Headroom" against railing, but no FLIR text names halos. [OPENED B-App, TN-DDE; halo = RECALL]
7. A mid-May eastern-Kansas cool-season sward is near heading, about 30–70 cm if unmown (brome mature 38–122 cm), LAI about 3–5. At that density Beer–Lambert gives roughly 60–85% of an AP mine's top hidden from nadir, and 50–80% of an AT top; a 10–20 cm mown sward hides far less. [SNIPPET MUext/KSU; COMPUTED]
8. Detection falls sigmoidally with occlusion (YOLOv8 PFM-1). 0–20% cover has little effect, and the real data follow the synthetic curve to 35%. Grass of 0.5–1 m "fully obscured" surface mines in a Dutch field test. [OPENED abstract Baur24; OPENED Mart]
9. Human-interpretation pixel thresholds: RGB 100% identifiable at about 125 px on target; thermal 100% anomaly at about 35 px and 60% identification at about 200 px. With the 6.8 mm Vue that means AT mines are identifiable only at about 5–10 m and AP mines are sub-anomaly at almost all heights. [SNIPPET BN25 + COMPUTED]
10. Labels in comparable studies cover image-visible targets only ("rather than every item known to have been placed"). Missed labels are the dominant noise type for tiny objects (AI-TOD: more than 50k recovered on relabelling). Layout knowledge decides marginal cases ("without prior knowledge" PFM-1 were indistinguishable from noise). [OPENED Mel; SNIPPET AITOD, Baur20]
11. In RGB, olive drab is low-saturation yellow-green-brown, below ExG/VARI vegetation thresholds (ExG Otsu ≈ 0.30, VARI ≈ 0). A greenness mask removes canopy and keeps soil, thatch and OD/sand/black mines; bright green plastic may be masked out with the grass. At May noon (zenith 20.6 deg) the specular point of flat tops sits at 0.38·H from nadir, inside the thermal frame, so glossy bodies show small saturated glints. Shadows are only about 0.38× object height. [SNIPPET Woeb/VARI; COMPUTED; RECALL]
12. Test plots typically carry flags (red survey flags beside tall-grass items), grid stakes, pin flags and foil or black GCP panels. Bare foil reads very cold and black panels read hot in LWIR; cones and flags are warm in sun. These mine-sized man-made blobs are prime false alarms and also shift per-frame AGC. Flag placement disturbs the vegetation and leaves cues. [OPENED Mel, Mart; SNIPPET GCP, APG]
