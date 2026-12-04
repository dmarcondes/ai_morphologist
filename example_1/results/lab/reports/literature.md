# Literature review: breast calcifications as a phenomenon (radiology, pathology, physics)

Scope: what calcifications are, how they form, how they appear in 2D digital screening mammograms, and how radiologists decide that a group is suspicious (BI-RADS 4–5). This report does not cover detection methods. No dataset or annotation files were consulted.

Evidence tags used throughout:
- **[E] established**: lexicon definitions, or findings reproduced across several studies.
- **[M] moderate**: one or two good studies, or numbers that vary a lot between series.
- **[U] uncertain**: a single source, a secondary source only, or my own derivation from physics (marked "derived").

---

## 1. BI-RADS lexicon for calcifications (ACR 5th ed. 2013; v2025 changes)

### 1.1 Typically benign morphology (BI-RADS 2) [E]
Descriptions from: UCLA BI-RADS teaching pages (uclahealth.org, "Mammography: Calcifications"); Radiology Assistant BI-RADS manual and "Differential of breast calcifications" (radiologyassistant.nl); Demetri-Lewis, Slanetz & Eisenberg, *AJR* 2012;198:W325 ("The focal group").

| Descriptor | Appearance / size |
|---|---|
| Skin (dermal) | Lucent-centred, polygonal or round, a few mm or smaller, tightly grouped ("paw print" from sebaceous glands). Common sites: inframammary fold, parasternal, axilla, areola. "Tattoo sign": the same constellation in both views. |
| Vascular | Parallel "tram-track" lines along a tortuous tubular course that does not point to the nipple. Early forms are stippled, or one wall only, and can mimic ductal calcifications. |
| Coarse / popcorn | Larger than 2–3 mm. Involuting (hyalinising) fibroadenoma. |
| Large rod-like | Smooth solid or discontinuous rods along ducts, radiating toward the nipple, usually bilateral, most common after age 60 (secretory disease / plasma-cell mastitis). Width threshold differs between sources: ">1 mm" in Radiology Assistant and older editions, "≥0.5 mm" in some 5th-edition summaries [U]. Radiopaedia: largest rods average about 4 mm long × 0.6 mm wide. |
| Round | Up to about 1 mm. The 5th edition uses "punctate" for <0.5 mm and "round" for ≥0.5 mm. Round calcifications form in lobular acini. |
| Rim (eggshell) | Wall usually <1 mm thick around a lucent centre (oil cyst, fat necrosis). Overall size ranges from <1 mm to >1 cm. |
| Dystrophic | Coarse, irregular, "lava-like", usually >1 mm (some sources say >0.5 mm). Appear 3–5 years after surgery or radiation in about 30% of treated women (Radiology Assistant). |
| Milk of calcium | Sediment in microcysts. Smudgy, round or amorphous on CC; crescent or "teacup" (meniscus) on the 90° lateral or MLO view. |
| Suture | Linear or tubular, sometimes knotted. Seen after radiation. |

**BI-RADS v2025** (Kaplan & Aydemir, *Diagnostics* 2026;16:2135, PMC13361901) [M]:
- "Milk of calcium" is renamed **"layering"**.
- "Punctate" is folded into "round", because sizes below 0.5 mm are impractical to measure.
- "Dystrophic" moves under "coarse".
- The suspicious descriptors and categories are unchanged.

### 1.2 Suspicious morphology [E]
Assessment categories: ACR 5th ed., via Radiology Assistant and Radiopaedia. Sizes are approximate.

| Descriptor | Definition | Size | Default category |
|---|---|---|---|
| Amorphous | Too small or hazy for a shape to be assigned | Usually <0.1–0.2 mm, near the resolution limit | 4B |
| Coarse heterogeneous | Irregular, conspicuous, tend to coalesce; smaller than dystrophic | 0.5–1 mm | 4B (multiple bilateral groups can be benign) |
| Fine pleomorphic | Varying sizes and shapes, more conspicuous than amorphous, no fine linear forms | <0.5 mm | 4B |
| Fine linear / fine-linear branching | Thin, linear, irregular, often discontinuous; casts of a duct lumen | Width <0.5 mm | 4C; category 5 if new and segmental |

**PPV for malignancy at biopsy, by morphology.** The atlas reference values are approximate: amorphous ≈21%, coarse heterogeneous ≈13%, fine pleomorphic ≈29%, fine linear ≈70%. Individual series:
- Burnside et al., *Radiology* 2007;242:388 (n=115, overall PPV 21.7%): coarse heterogeneous 7%, amorphous 13%, fine pleomorphic 29%, fine linear 53%.
- Bent et al., *AJR* 2010;194:1378: fine linear 70%, fine pleomorphic 28%, coarse heterogeneous 20%, amorphous 20%, typically benign 0%. By category: 4A 13%, 4B 36%, 4C 79%, 5 100%.
- Park et al., *AJR* 2019;213:710 (n=469): amorphous 15.9%, coarse heterogeneous 31.7%, fine pleomorphic 58.2%, fine linear 90.6%.
- Youk et al., *Korean J Radiol* 2019 (n=194): amorphous 13.0%, coarse heterogeneous 11.1%, fine pleomorphic 68.5%, fine linear 85.7%.
- Lazarus et al., *Radiology* 2006;239:385 (masses and calcifications combined): 4A 6%, 4B 15%, 4C 53%, 5 91%.

The rank order is robust: fine linear > fine pleomorphic > {amorphous ≈ coarse heterogeneous} [E]. The absolute values vary about two-fold between series [M].

**Historical precursor** (Le Gal et al., *Bull Cancer* 1984, n=227 excised clusters) [M]:
- Type 1, annular: 0% malignant.
- Type 2, regular punctiform: 22%.
- Type 3, "too fine to characterise": 40%.
- Type 4, irregular punctiform: 66%.
- Type 5, vermicular (linear): 100%.

### 1.3 Distribution [E]

| Descriptor | Definition | PPV |
|---|---|---|
| Diffuse | Random throughout one or both breasts. Bilateral diffuse round or amorphous calcifications are almost always benign. | ≈0% (0/4 in Shin et al., *AJR* 2010;195:1466) |
| Regional | More than 2 cm in greatest dimension (more than about 2 cc), not ductal, less than a whole quadrant or breast | 26% (atlas); 10–31% in series; 14% (Shin) |
| Grouped (formerly "clustered") | ≥5 calcifications within 1 cm of each other (lower bound), up to a larger number spanning ≤2 cm (upper bound). Older wording: "≥5 in 1 cm³" (Demetri-Lewis 2012) or "≥5 in 1 cm²". | ≈31% (atlas; Park 2019 31.3%); 38% (Shin); 26% (Youk) |
| Linear | In a line, which may branch; suggests a duct | ≈60% (atlas); 50–83% |
| Segmental | Triangular or cone-shaped with apex toward the nipple (one lobe/duct system) | ≈62% (atlas); 74–81% (Liberman *AJR* 1998; Shin 2010; Park 2019 77.9%) |

Further points on distribution [E]:
- Several similar groups scattered in both breasts favour benign disease. A single isolated group favours malignancy (Radiology Assistant; Sickles, *Radiology* 1986;160:289).
- Distribution modifies morphology. For example, fine linear calcifications in a linear or segmental distribution should be 4C (Bent 2010; Park 2019).

### 1.4 What counts as a "cluster" [M]
- **Modern lexicon:** ≥5 within 1 cm, extending to at most 2 cm (ACR 2013). The Radiology Assistant adds that morphology outweighs number: suspicious calcifications should be biopsied even if fewer than 5.
- **"≥3 in 1 cm²":** widespread in CAD and engineering literature (e.g. IEEE TBME 2014 topology paper). I could not trace it to a primary radiology source; attributions to Kopans or Sickles are **unverified** [U].
- **Egan et al., *Radiology* 1980;137:1** (8,000 women, 16 years): all clusters of "stippled" calcification warranted histology. As quoted in a mammography atlas chapter (oncohemakey "Analysis of calcifications"), 84% of cancers with microcalcifications had >10 calcifications in the group.
- **Millis et al.** (same secondary source): 6 of 33 cancers had fewer than 5 calcifications.
- **Le Gal 1984:**
  - >30 calcifications → 56% malignant.
  - >10 calcifications within a 5 mm diameter → 57% malignant.
  - Multiple clusters → 70% malignant.
  - Unequal sizes: not significant.
- **Fondrinier et al., *World J Surg* 2002** (n=211, 47% malignant):
  - Univariate: morphology, number per cluster, linear or triangular shape, cluster diameter and number of clusters were all significant.
  - Multivariate: only Le Gal type 4/5 morphology and cluster diameter >25 mm remained.
  - Within irregular punctiform clusters, >20 calcifications was significant.
- **Park et al., *Clin Radiol* 2000** (57 lesions): mean 16.4 calcifications per 0.25 cm² in malignant and 16.7 in benign lesions. Density per unit area does **not** discriminate, and typical clusters far exceed the "5 per cm²" definition.

---

## 2. What drives a BI-RADS 4/5 versus 2/3 call for a calcification group

**Order of importance stated in the radiology literature** [E]:
1. Morphology first.
2. Then distribution.
3. Then change over time.
4. Then number, extent, associated findings and laterality.

Sources: Sickles 1986; Fondrinier 2002; atlas chapter.

Sickles' structured approach (1986) has three steps:
1. Discard the characteristically benign forms.
2. Call suspicious any *isolated parenchymal cluster of tiny calcific particles*.
3. Optionally downgrade some to "probably benign".

**Elements radiologists weigh:**
- **Morphology and pleomorphism.** Variability of shape, size and density within the group is the core of "fine pleomorphic". Linearity or branching is the strongest single sign.
- **Size of particles.** Small (<0.5 mm) and irregular is suspicious. Large (>1 mm), smooth, lucent-centred or dense-and-coarse is benign.
  - Buchbinder et al., *Acad Radiol* 2002 (160 malignant / 100 benign clusters, obviously benign cases excluded): mean particle length >0.41 mm was malignant 77% of the time. Within the *suspicious* range, malignant clusters had larger and more irregular particles than benign ones [M].
- **Number and extent.** More calcifications and larger extent increase suspicion (Le Gal; Fondrinier). DCIS clusters are more extensive at biopsy: median long axis 10 mm versus 6 mm for benign (Grimm et al., *Radiology* 2019;292:77) [M].
- **Distribution.** Linear or segmental raises suspicion strongly. A single group is more suspicious than multiple bilateral groups.
- **Uniformity.** Uniform round or punctate particles in a single group, on a baseline exam after full diagnostic work-up, are BI-RADS 3. Only 1 of 1,234 such clusters (≈0.1%) proved malignant (Sickles, *Radiology* 1991;179:463; overall PPV of probably-benign lesions 0.5%) [E].
- **Laterality and multiplicity.** Bilateral, multiple, similar → benign. Unilateral or single → suspicious (Radiology Assistant).
- **Temporal change.**
  - New, increasing, or more extensive calcifications are an indication for biopsy. Radiopaedia: punctate calcifications that are new, increasing, linear or segmental → BI-RADS 4.
  - New calcifications with typically benign forms (vascular, dermal, fat necrosis) need no work-up (atlas chapter).
  - Stability for ≥2 years supports benignity **only** if morphology is benign.

**Stability does not exclude malignancy** [E]. Lev-Toaff et al., *Radiology* 1994;192:153:
- Of 105 malignant calcification cases with prior exams, 26 (24.8%) were stable for 8–63 months (mean 25 months).
- Invasive ductal carcinoma was found in 12% of the stable cases versus 37% of the 79 cases with new or increasing calcifications.

**Growth rates** [M]. Grimm 2019: long-axis extent grew by a median 96%/yr for DCIS (95% CI 72–224%) versus 68%/yr for benign calcifications. Only 74 of 404 DCIS cases (18%) had calcifications visible on a mammogram taken ≥6 months before biopsy.

**DCIS presentation** [E]:
- About 80% of DCIS present as calcifications at mammography; about half of these are fine pleomorphic and grouped (Radiology state-of-the-art review 2022, doi:10.1148/radiol.211839).
- About 75% present as calcifications only (*AJR* 2018 "DCIS: the whole truth").
- Overall range: 62–98% with calcifications, 2–23% as mass only (*AJR* 2008, doi:10.2214/AJR.07.2206).
- Dershaw et al., *Radiology* 1989;170:411: 68% calcifications alone, 30% calcifications within a mass.
- DCIS is about 20–30% of screen-detected cancers. About 50% of all breast cancers have associated calcifications, and up to 69% of cancers presenting solely as calcifications are non-invasive (atlas chapter) [M].
- Mammographic extent of calcification often **underestimates** histological DCIS extent, especially in micropapillary/cribriform types. 51% of DCIS were larger than 50 mm at mastectomy (Holland et al., *Lancet* 1990;335:519) [E].

**Visibility on the prior exam** [M]:
- Birdwell et al., *Radiology* 2001;219:192: of 427 screen-detected cancers with priors, 286 (67%) had lesions visible in retrospect and 112 (26%) were judged actionable. Of the missed lesions, 30% were calcifications, half of them clustered or pleomorphic.
- Mordang et al., *Breast Cancer Res Treat* 2018 (Dutch cohort of 63,895 women): screening sensitivity for cancer-related calcifications was only 45.5% at 99.5% specificity. Calcifications related to the later cancer were detectable on the prior exam in about 44% of screen-detected cancers and 14% of interval cancers. 68% of those that could have been detected earlier were invasive at diagnosis.
- Filev et al., *Med Phys* 2008: in 261 serial pairs with biopsied clusters, a corresponding cluster could be detected on the prior in 91% (238/261). 30 of 261 prior clusters were rated very subtle (9–10 on a 10-point scale).

The overall picture: a suspicious group in the recent exam is often faintly present, smaller, or with fewer particles on the prior. [U] The fraction depends heavily on selection.

---

## 3. Pathology: how calcifications form

**Chemistry** [E] (Frappart et al., *Hum Pathol* 1984; Radi 1989; reviews: Cox & Morgan, *Bone* 2013; *Br J Cancer* 2012; *Mol Clin Oncol* 2022):
- **Type I, calcium oxalate (weddellite, dihydrate).**
  - Amber, birefringent, pyramidal or planar crystals.
  - Arises from secretion, almost exclusively in benign apocrine-lined cysts, rarely LCIS.
  - Poorly seen on H&E, so pathologists can miss it.
  - Lesions with only type I calcifications made up about 12% of benign biopsies.
- **Type II, calcium phosphate (mainly hydroxyapatite, often carbonated or Mg-substituted).**
  - Grey-white, opaque, ovoid or irregular.
  - Arises from necrosis or degeneration, and possibly from active "osteoblast-like" mineralisation.
  - Found in both benign (fibrocystic change, adenosis, fibroadenoma) and malignant (DCIS, IDC) lesions.
  - Lower carbonate content and Mg-HA are associated with malignancy (Raman studies).

**Benign mechanisms** [E] (Tse et al., *J Clin Pathol* 2008;61:145; Radiology Assistant):
- **Lobular (acinar) calcifications.** Fill dilated acini of a terminal duct lobular unit (TDLU: 1–2 mm across, 10–120 acini). They produce uniform, round or punctate, sharply outlined particles, often in "florets" (clusters of about 5–20 round particles occupying one lobule) or diffusely. Causes: adenosis, cystic hyperplasia, sclerosing adenosis (smaller, less uniform, can mimic ductal), ALH/LCIS.
- **Milk of calcium.** Sediment in microcysts. Its shape depends on gravity.
- **Fibroadenoma.** Involution and hyalinisation start peripherally, then coarsen to popcorn larger than 2–3 mm. Early small particles can look suspicious.
- **Fat necrosis.** Saponification around an oil cyst gives rim or eggshell calcification. Dystrophic forms follow surgery or radiation.
- **Secretory disease.** Calcified intraductal secretions give large rods along dilated ducts; periductal forms are lucent-centred.
- **Vascular.** Mönckeberg-type medial calcification of arteries (tram-track). Associated with age, diabetes, chronic kidney disease and secondary hyperparathyroidism.
- **Skin.** Dystrophic calcification of sebaceous glands and hair follicles gives lucent-centred, polygonal particles.

**Malignant mechanisms** [E]:
- **High-grade (poorly differentiated) DCIS.** Central comedo necrosis calcifies. Holland et al., *Semin Diagn Pathol* 1994 call this "amorphous calcification" histologically. The calcified necrosis forms a **cast** of the duct lumen: fine linear, branching, Y/V-shaped, interrupted ("casting"), following the duct toward the nipple.
  - Duct lumens involved are about 1–2 mm; casts are typically <0.5 mm wide.
  - Comedo DCIS: calcifications in 96% with comedonecrosis versus 61% without; linear forms in 47% versus 18% (Evans; Stomper, as cited in the atlas chapter).
- **Low-grade (well-differentiated, cribriform/micropapillary) DCIS.** Psammomatous, laminated calcifications in secretory spaces, giving granular, punctate or amorphous clusters. This is mammographically similar to benign lobular calcification and is why "uniform round" is not 0% risk.
- **Cancerisation of lobules.** DCIS extending into acini gives round, lobular-pattern clusters.
- Linear or branching casting is associated with HER2-positive, high-grade DCIS. Clustered calcifications are associated with ER-positive DCIS (Bae et al., *Eur Radiol* 2013).

**Shape follows the compartment** [E]:
- **Acinar or lobular:** round, punctate, uniform, in rosettes about 1–2 mm across.
- **Ductal:** linear, branching, pleomorphic, irregular density, aligned along ducts radiating to the nipple.

---

## 4. Physics of image formation in full-field digital mammography (FFDM)

### 4.1 Beam and geometry [E]
- **Targets and filters:** Mo/Mo, Mo/Rh and Rh/Rh (GE); W/Rh and W/Ag (Hologic Selenia Dimensions); Mo and W targets (Siemens Inspiration, NHSBSP report 0909, 2009).
- **Tube voltage:** 25–35 kVp. Effective energies about 17–22 keV after the breast.
- **Geometry:** source-to-image distance about 65 cm. Nominal focal spot 0.3 mm (contact) or 0.1 mm (magnification ×1.5–1.8).
- **Breast:** compressed thickness median 5.2 cm (95% range 2.4–7.9 cm); projected CC area median 146 cm² (Boone et al., *Med Phys* 2000;27:2408).
- **Focal-spot blur** [U, derived]: for a calcification 2–4 cm above the detector, blur ≈ f × OID/SOD ≈ 0.3 mm × (0.03–0.07) ≈ 10–20 µm. This is small relative to 70–100 µm pixels.

### 4.2 Beer–Lambert and attenuation
I = I₀ exp(−∫μ dz). Locally, a calcification of thickness t changes the log signal by Δln I ≈ −(μ_calc − μ_tissue)·t.

Linear attenuation coefficients, μ (cm⁻¹). NIST XCOM elemental and ICRU-44 tissue tables, mixed by mass fraction (derived):

| Material (density, g/cm³) | 18 keV | 20 keV | 22 keV |
|---|---|---|---|
| Adipose (ICRU, 0.95) | ~0.65 | 0.54 | 0.47 |
| Breast 50/50 (ICRU, 1.02) | 0.91 | 0.70 | 0.60 |
| Fibroglandular (Johns & Yaffe, *PMB* 1987) | ~1.03 | ~0.80 | – |
| Calcium oxalate monohydrate (2.2) | – | 9.1 | 7.0 |
| Weddellite (1.94) | – | 7.3 | 5.6 |
| Hydroxyapatite, solid (3.16) | – | 20.7 | 15.8 |
| Hydroxyapatite, 2.0 | – | 13.1 | 10.0 |
| Aluminium (2.70) | 12.6 | 9.3 | 7.2 |

Johns & Yaffe give adipose ≈0.46 at 20 keV, lower than ICRU.

**Real calcifications** [M]: Warren et al., *Phys Med Biol* 2013;58:N103 (mastectomy specimens) measured an aluminium-equivalent thickness of **0.85 × the calcification diameter** on average. Calcium oxalate ≈1.0× Al. Solid hydroxyapatite is 2.2× Al, which overestimates contrast. Biological calcifications are porous, hydrated mixtures.

**Derived subject contrast** (Al-equivalent 0.85·d against 50/50 tissue, no scatter, no blur), Δln I per diameter d:

| d | 18 keV | 20 keV | 22 keV |
|---|---|---|---|
| 0.1 mm | 0.10 | 0.07 | 0.056 |
| 0.2 mm | 0.20 | 0.15 | 0.11 |
| 0.3 mm | 0.30 | 0.22 | 0.17 |
| 0.5 mm | 0.50 | 0.37 | 0.28 |

- **Comparison with tissue:** fibroglandular versus adipose Δμ ≈ 0.3 cm⁻¹, so a 200 µm calcification has about the same contrast as 3–5 mm of extra glandular tissue. Tiny particles stand out against texture because they are *small and sharp*, not because of extreme amplitude.
- **Scatter** reduces contrast by a factor 1/(1+SPR).
  - Without a grid, SPR ≈ 0.3 (3 cm), 0.47 (5 cm), 0.65 (7 cm) for a 12 cm wide breast (Boone 2000 parametrisation, derived).
  - With a grid, residual SPR is typically about 0.1–0.3 [U].
- **Expected contrast in practice** [U, derived]: Δln I ≈ 0.03–0.06 for 100 µm, 0.08–0.15 for 200 µm and 0.2–0.35 for 500 µm calcifications. Peak contrast of particles ≤ 2 pixels wide is further reduced by blur (§4.3).

### 4.3 Detectors and blur [E]

| System | Detector | Pixel | Notes |
|---|---|---|---|
| Hologic Selenia / Dimensions | a-Se direct | 70 µm (140 µm binned in DBT) | MTF at Nyquist (7.1 mm⁻¹) >45%; 14-bit raw |
| Siemens Mammomat Novation DR | a-Se direct, 250 µm Se | 70 µm, 3328×4096 | Linear response (R² 0.999); MTF at Nyquist >40% |
| Siemens Mammomat Inspiration / Revelation / B.brilliant | a-Se direct | 85 µm, 2816×3584 | Linear response with offset 50 (NHSBSP 0909) |
| GE Senographe 2000D/DS/Essential | CsI:Tl + a-Si (indirect) | 100 µm | Lower MTF at high frequency; "FineView" MTF-restoration filter |
| Fuji Amulet | a-Se, optical readout | 50 µm | – |

Sources for the table: NHSBSP equipment reports 0909 and 1306; AAPM 2012 summer school slides; Saunders/Samei Novation evaluation; Phys Med Biol QA comparison (a-Se has significantly higher MTF than CsI).

- **Which systems match the lab's images:** "70 µm, a-Se, 12-bit" fits Siemens Novation or Hologic Selenia, with 12-bit for-presentation output. The raw dynamic range is 14 bits [M].
- **Blur in a-Se:** essentially pixel-aperture limited (sinc MTF, ≈0.64 at Nyquist ideally). A 100 µm calcification therefore covers about 1–2 pixels of a 70 µm grid.
- **Blur in CsI:** an additional light-spread PSF of roughly 50–100 µm width [U].

### 4.4 Noise [E/M]
- **Raw ("for processing") images** are linear in detector air kerma K, plus an offset. Pixel variance follows the usual decomposition σ² = e + q·K + s·K²:
  - e: electronic noise, constant.
  - q·K: quantum (Poisson) noise, linear in signal, dominant in normal exposures.
  - s·K²: structure / fixed-pattern noise.
  - Used in NHSBSP image-simulation work (Mackenzie et al., *Med Phys* 2012;39:2721; Warren et al., *Med Phys* 2012;39:3202). The exact form is my synthesis [M].
- **Quantum level** [U, derived]: at about 20 keV, 1 µGy ≈ 5.8×10³ photons/mm². Detector air kerma is typically ~50–150 µGy. With DQE about 0.5, a 70 µm pixel receives on the order of 10³ effective quanta, so relative noise is about 3% per pixel.
- **After the log transform**, quantum noise variance is ∝ 1/K. It is larger under dense tissue and in thick regions, and smaller near the skin line before peripheral equalisation.
- **Noise power spectrum:** quantum NPS is roughly white, shaped by the MTF² in CsI systems.
- **Anatomical "noise"** is a power law, P(f) = B/f^β:
  - β ≈ 3 in mammograms (Burgess, Jacobson & Judy, *Med Phys* 2001;28:419).
  - Range 1.5–3.5 for natural scenes and mammograms (Burgess & Judy, *JOSA A* 2007).
  - β = 2.47 ± 0.20 in low-risk women and 2.92 ± 0.28 in BRCA carriers (Li et al., *J Digit Imaging* 2008).
  - Higher β goes with denser breasts (Chen, Abbey & Boone, *PMB* 2013).
- **Consequence:** at the 1–5 cycles/mm scale of calcifications, quantum noise dominates. Anatomical structure dominates below about 1 cycle/mm, i.e. at the scale of masses [M].
- **Detection threshold:** CDMAM contrast-detail threshold gold thickness correlated with observer calcification detection (R² = 0.94 for 0.1 mm discs; Warren 2012).
  - Calcification detection dropped with CR versus DR: AFROC 0.84 → 0.63, about 30% lower sensitivity.
  - Detection also fell with dose reduction.
  - Practical visibility limit: roughly 100–150 µm particles in DR [M].

### 4.5 "For presentation" processing [M]
Vendor algorithms are proprietary. Pisano et al., *RadioGraphics* 2000;20:1479 and Byng et al., *Radiology* 1997 describe the generic building blocks:
1. Log or similar compressive transform, so brightness tracks summed attenuation.
2. **Peripheral / thickness equalisation**, which flattens the falling thickness near the skin line.
3. Multiscale contrast enhancement and **unsharp masking**, which amplify small, high-frequency objects and edges and can create dark halos around bright calcifications.
4. Sigmoid or nonlinear LUT and windowing.
5. Inversion, so dense = bright, then 12-bit output.

Effects for a model:
- Brightness is a **monotone but spatially varying, nonlinear** function of attenuation. Local contrast of a calcification depends on the background level and on the enhancement filter.
- Noise is no longer simply Poisson-shaped.
- Edge enhancement inflates small-object peaks and also noise peaks.
- Algorithm choice changes detectability. Zanca et al., *Med Phys* 2009 (Siemens Novation raw data, five algorithms): JAFROC F = 8.5, p < 0.0001; OPVIEW v2 best, OPVIEW v1 worst. Warren 2012 found no difference between Hologic and Agfa processing.
- A UK survey found 2–7 software versions in use per system model and large visual differences (Mackenzie et al., SPIE IWBI 2024, arXiv:2501.13595).
- At least one vendor may apply geometric transforms (DICOM discussion) [U].

---

## 5. Confounders and mimics

| Mimic | Distinguishing features | Source |
|---|---|---|
| Skin (dermal) calcifications | Lucent centre, polygonal, near skin line / inframammary fold / axilla / areola, tight "paw print". Tattoo sign (same pattern in CC and MLO). Confirmed by tangential view. | Giess et al., *RadioGraphics* 2011;31:1959; atlas chapter |
| Vascular calcifications | Parallel tracks, tortuous course over centimetres, not converging on the nipple. Single-wall or early stippled forms mimic ductal calcifications; magnification resolves them. | Radiology Assistant; atlas chapter |
| Deodorant / antiperspirant (aluminium), talc, zinc oxide ointment, powders, creams, adhesive tape, tattoo pigment | Projected over axilla or skin folds, stippled, superficial. Disappear after washing and repeating the view. Stick deodorants mimic calcifications more than roll-ons. | *Eur J Radiol* 2014;83:279; Demetri-Lewis 2012; atlas chapter |
| Detector / processing artifacts | Dead or hot pixels and lines, "high-density" processing artifacts, dust, fingerprints in the film era. One view only; do not reproduce on repeat. FFDM artifacts in 3.4% of images (patient-related 1.7%), more often with direct a-Se and crossed grids. | Choi et al., *J Digit Imaging* 2014; Geiser et al., *AJR* 2011 |
| Milk of calcium | Different shape between views (smudgy on CC, crescent on MLO or lateral). Often multiple, bilateral. | §1.1 |
| Lymph-node calcifications / gold | Within the node outline in the axillary tail. Gold from chrysotherapy gives fine stippling. | Helvie et al., *AJR* 1988; atlas chapter |
| Overlapping structures | Crossing trabeculae or Cooper's ligaments and vessel crossings make small bright summation spots that lack the sharp, high-contrast edge of calcium and are not reproduced in the other view. Ligaments are linear but low contrast and long. | general radiology teaching [M] |
| Noise peaks | Isolated single-pixel maxima at the quantum level, especially after edge enhancement. Not reproducible in the other view. | §4 |
| Clips / markers / sutures / BB skin markers | Geometric, metallic (much denser than calcium), known history. | general |

**Vascular calcification prevalence** [E]:
- Breast arterial calcification (BAC) is seen in 12.7% (95% CI 10.4–15.1%) of screening women (meta-analysis, PubMed 25568948). Single studies range from 8% to 18%.
- Strongly age-dependent: about 0.5% under 50 years, odds roughly doubling per decade, about 50% by age 80. Also linked to diabetes and chronic kidney disease (Circulation review 2019; Mount Sinai cohort, PMC12952716).

**Prevalence of calcifications in general** [U]:
- Benign calcifications of some kind are present on a large fraction of mammograms ("about half", uncited review).
- 32% of mammograms had any calcification in a Nepalese hospital series (PMC9107908).
- Only 6% of negative/benign screens are *coded* with calcifications in the US BCSC registry, because most are not reported.
- I found no reliable figure for isolated scattered punctate calcifications. They are very common and unreported.

**One-view findings:** calcifications are only 1.1–1.6% of one-view-only screening findings. DCIS calcifications are usually seen on both views (*AJR* 2018;211:445) [M].

---

## 6. Two-view and temporal geometry

**CC ↔ MLO correspondence** [M]
- Radiologists use the **nipple-to-lesion distance** (the arc method): the radial distance from the nipple is approximately preserved between views if the nipple is in profile.
- Wang et al., *BMC Med Imaging* 2025;25:322 (711 patients, 499 calcification lesions; Hologic): matching error of the annular-band (arc) method had median 5.8 mm (IQR 2.4–10.7 mm), maximum 39 mm. A "straight strip" parallel to the chest wall gave median 4.6 mm (IQR 1.9–8.2). Their geometric model gave median 3.0 mm (IQR 1.5–5.6).
- Other approaches: epipolar-line prediction gives mean 6.8 ± 5.9 mm. Van Engeland et al. (*Med Phys* 2006) linked 82% of true regions correctly using nipple-distance features.
- **Practical tolerance:** about ±1 cm covers most cases. ±1.5–2 cm is needed for the tail.
- Because MLO is oblique (about 45°), the medial/lateral position on CC maps to a vertical shift on MLO. Lateral lesions project higher on MLO than on a true lateral view ("lateral lesions fall, medial rise" on ML versus MLO).

**View-dependent appearance** [E]:
- Milk of calcium: smudgy or round on CC, crescent or teacup on MLO or lateral.
- Skin calcifications: same constellation (tattoo sign) in both views; tangential projection shows them in the skin.
- True parenchymal clusters keep a broadly similar number and extent in both views, but their individual particle shapes change with projection.
- Linear or segmental clusters keep their orientation toward the nipple.

**Prior ↔ recent correspondence** [M]:
- Hadjiiski et al., *Med Phys* 2001;28:1070 (124 temporal pairs, masses): after regional registration, mean centroid error 4.2 ± 5.7 mm overall and 2.4 ± 2.1 mm for well-registered cases.
- Timp et al., *Med Phys* 2005: 82% of temporal mass pairs correctly linked.
- For calcification clusters, Filev 2008 linked 86.6% of current–prior pairs automatically.
- Positioning and compression differ between exams, so expect registration errors of several mm (≈2–10 mm) and local deformation. Exact pixel correspondence is unrealistic.

**How radiologists judge "new/increasing"** [M]:
- Side-by-side visual comparison of the same view, looking at:
  - presence or absence of the group;
  - number of particles;
  - extent (long axis);
  - new linear or branching forms.
- Stability is usually judged over ≥2 years.
- New *benign-type* calcifications are not upgraded.
- "Increasing" in DCIS: extent grows about 96%/yr versus 68%/yr for benign (Grimm 2019).

---

## 7. Statistics for modelling

| Quantity | Value | Evidence |
|---|---|---|
| Individual suspicious particle size | 0.05–0.5 mm typical. Mean 0.21 mm (range 0.05–1.18) in 33 real mastectomy clusters (Warren 2012). Malignant typically ≤0.2–0.5 mm. Mean length >0.41 mm leans malignant within suspicious clusters (Buchbinder 2002). | M |
| Benign particle sizes | Round 0.5–1 mm, punctate <0.5 mm, rods ≥0.5–1 mm wide × several mm long, popcorn >2–3 mm, rim / lucent-centred <1 mm to >10 mm, vascular tracks of centimetres | E |
| Calcifications per suspicious cluster | ≥5 by definition. Median 16 (range 7–46) in Warren's real clusters. >10 in 84% of cancers (Egan). >20–30 raises PPV (Le Gal, Fondrinier). 18% of cancers have <5 (Millis 6/33). | M |
| Local density | Mean about 16 per 0.25 cm² (≈64 per cm²) in both benign and malignant clusters (Park 2000). >10 within 5 mm diameter is common. | M |
| Cluster extent | Grouped ≤2 cm by definition. 1.2–8.5 mm (mean 3.9 mm, equivalent disc) in subtle clusters (Warren). Median long axis 10 mm for DCIS versus 6 mm benign at biopsy (Grimm). >25 mm independently predicts malignancy (Fondrinier). Regional >2 cm. | M |
| Spacing between particles | [U, derived] 16 particles in a disc of about 4 mm gives a nearest-neighbour spacing of about 0.5–1 mm. "Within 1 cm of each other" is the lexicon upper bound. Mean number of neighbours 3.8 (benign) versus 4.8 (malignant) (*AJR* 2004;182:705). | U |
| Subject contrast (Δln I) | 0.03–0.06 (100 µm), 0.08–0.15 (200 µm), 0.2–0.35 (500 µm), before blur | U (derived) |
| Noise | About 3% per 70 µm pixel (quantum). Anatomical background β ≈ 2.5–3. | M |
| Biopsy PPV of calcifications | About 20–30% overall (Burnside 21.7%; Bent 28.8%) | E |
| BAC prevalence | 12.7%, rising with age to about 50% at 80 | E |
| Interobserver κ | Calcification morphology 0.36 and distribution 0.47 (Berg et al., *AJR* 2000;174:1769). Morphology 0.32, distribution 0.50, final category 0.28 (Lazarus 2006). Morphology 0.31, distribution 0.29, final category 0.27 (Gülsün et al., *Eur J Radiol* 2003). Biopsy-versus-follow-up for clustered calcifications, 10 readers: κ = 0.19, with all readers agreeing in only 13% of cases (Jiang et al., *Radiology* 2001;220:787). Five readers agreed on management in only 55% of lesions (Berg 2000). Agreement is highest for fine linear and for round / milk of calcium (Gülsün). | E |

---

## 8. Implications for a mathematical model

### 8.1 Parameter ranges
These assume 70 µm pixels and 12-bit for-presentation images.

- **Particle size.** Model suspicious particles as 0.05–0.5 mm (≈1–7 pixels), centred around 0.1–0.3 mm. Particles below about 0.1 mm (≤1.5 pixels) are at the resolution and noise limit, so expect "amorphous" faint blobs [M].
- **Benign coarse objects.** Treat ≥0.5–1 mm compact objects (≥7–14 pixels), or elongated objects ≥0.5 mm wide, as benign-type unless pleomorphic and grouped [E].
- **Contrast.** Expected log-domain peak contrast is about 0.03–0.35 depending on size. In processed images, model brightness as a monotone, locally varying function of attenuation.
  - Use **local** background estimation at about 0.5–2 mm scale: equalisation and unsharp masking break global calibration.
  - Expect dark halos from edge enhancement around bright particles.
- **Noise.** Quantum noise is roughly white at the calcification scale with about 3% relative σ in raw data. In log or processed data its variance is larger in dense or thick regions.
  - Use a locally estimated noise scale, e.g. a robust median absolute deviation of a high-pass band, rather than a global threshold.
  - The background has a 1/f^β spectrum with β ≈ 2.5–3, so a band-pass at about 1.5–5 cycles/mm (scales 0.1–0.35 mm) maximises particle signal against structure [M].
- **Cluster definition.**
  - Group particles by single-linkage or proximity at about 1 cm (lexicon "within 1 cm of each other"), with total extent ≤2 cm for "grouped". Larger extents are "regional", or "segmental/linear" if elongated toward the nipple.
  - Minimum count: 5 per the lexicon. Allow 3–4 when morphology is suspicious, since about 18% of cancers have fewer than 5.
  - Typical suspicious cluster: about 5–50 particles, extent about 2–15 mm, nearest-neighbour spacing about 0.5–2 mm.
- **Two-view consistency.** Same nipple distance within about ±10 mm (median arc error 6 mm, IQR 2–11, tail to about 40 mm). Expect similar particle count and extent in both views.
  - Constellations identical in both views near the skin → skin calcifications.
  - Shape changing from round on CC to crescent on MLO → milk of calcium.
- **Temporal consistency.** Prior-to-recent registration error is about 2–10 mm. Compare at cluster level (count, extent, density), not pixel level.
  - Absent → present, or count/extent increased by about ≥50–100%, counts as "new/increasing".
- **Context.** Vascular tracks (centimetre-long, paired, tortuous) and the skin band (a few mm inside the skin line) should be modelled as separate calcium classes, not as suspicious groups.

### 8.2 Criteria radiologists use to call a group suspicious, in order of importance

1. **Morphology** [E]: fine linear or branching > fine pleomorphic (varied shapes, sizes and densities, <0.5 mm) > amorphous or coarse heterogeneous. Typically benign forms (lucent-centred, rim, popcorn, large rods, tram-track, layering) veto suspicion.
2. **Distribution** [E]: segmental or linear > grouped (a single isolated group) > regional > diffuse or bilateral multiple similar groups (benign).
3. **Temporal change** [E/M]: new or increasing in number or extent → upgrade. Stable for ≥2 years with benign morphology → benign. Stable with suspicious morphology is *still* biopsied (25% of malignant calcifications are stable).
   - In this study all priors were read as normal/benign. So suspicious groups in the recent exam are either new, grown, or previously overlooked faint precursors; the latter occurs in about 18–44% of cancers.
4. **Heterogeneity within the group** [M]: variability of size, shape and brightness among particles (pleomorphism). Uniform round particles in a group → BI-RADS 3 (≈0.1–0.5% malignant).
5. **Number and extent** [M]: more particles (>10–20) and larger extent (>10 mm, especially >25 mm) increase suspicion. Number per unit area alone does not discriminate.
6. **Laterality and multiplicity** [M]: unilateral and single groups are more suspicious than bilateral multiple groups. Only one breast is available here, so this is weakly usable.
7. **Associated findings** [E]: mass, distortion or asymmetry. Not the focus here.

### 8.3 Caveats
- **Radiologist variability:** the target is radiologists' judgement, and they disagree a lot: κ ≈ 0.3–0.5 for descriptors and 0.2–0.4 for final category or biopsy decisions. Borderline groups (amorphous, small grouped punctate) are where judgements are least reproducible, and some irreducible label noise should be expected there [E].
- **PPVs vary between series** (e.g. fine pleomorphic 28–68%). Use rank order, not absolute values [E].
- **Uncertain items:**
  - Historical "≥3 per cm²" cluster definitions and their attribution.
  - Exact large-rod width threshold (0.5 versus 1 mm).
  - Derived contrast and noise magnitudes. These depend on kVp, target/filter, thickness, grid and vendor processing.
  - Prevalence of isolated punctate calcifications.
  - The fraction of suspicious groups visible on the prior exam.
