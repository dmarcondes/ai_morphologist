# Round 2 literature check (r2_lit)

Scope: textbook and journal knowledge only. I did not open any dataset or any page about a dataset's annotations. This round adds to lit_S.md and reports/literature.md and does not repeat them except where a statement needs it.

**How I accessed sources:**
- **[O] opened:** I opened the page or PDF and read the text myself.
- **[A] abstract:** I read the PubMed or Europe PMC abstract through the Europe PMC REST API (`https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:...`).
- **[S] snippet:** search-engine snippet only.
- **Blocked:** AJR (ajronline.org), RSNA (pubs.rsna.org), SciELO and the NCBI Bookshelf (StatPearls) all returned 403 or a captcha. So AJR and RadioGraphics body text is [S] unless an abstract is given.
- **No atlas:** I did not have the ACR atlas itself.
- **BI-RADS wording sources:**
  - **v2025 (6th edition) wording, [O]:** the official ACR "Mammography v2025 Manual, Appendix B, Mammography Lexicon Summary Form" (page footer "ACR BI-RADS 6e", dated 11/13/25). It is hosted at https://www.radiologyofindiana.com/wp-content/uploads/2026/02/BI-RADS-Summary-Form-Mammography.pdf.
  - **5th-edition (2013) wording:** taken from peer-reviewed or society sources that quote it and cite the atlas.

**Where the main sources are cited below:**
- **Chile 2016:** Arancibia Hernández P, Taub Estrada T, López Pizarro A, Díaz Cisternas M, Sáez Tapia C. Calcificaciones mamarias: descripción y clasificación según la 5.ª edición BI-RADS. *Rev Chil Radiol* 2016;22:80-91, doi:10.1016/j.rchira.2016.06.004. Its ref. 12 is D'Orsi, Sickles, Mendelson, Morris, ACR BI-RADS Atlas 5th ed., 2013. Full text [O] via https://www.elsevier.es/es-revista-revista-chilena-radiologia-222-articulo-calcificaciones-mamarias-descripcion-clasificacion-segun-S0717201X16300288. It is in Spanish; translations are mine.
- **Pesce RSNA 2017:** Pesce K, Orruma MB, Hadad C, Bermúdez Cano Y, Secco R, Cernadas A. "BI-RADS Terminology for Mammography Reports: What Residents Need to Know". RSNA 2017 education exhibit BR176-ED-X, quoting the 5th edition. [O] slide transcript at https://www.slideserve.com/gali/patiente-95-ans-suspicion-d. This is a society exhibit, not a peer-reviewed paper.
- **Lucena ECR 2019:** Lucena González MJ et al. "Imaging Evaluation of Ductal Carcinoma in Situ". ECR 2019 EPOS C-1596. [O] https://epos.myesr.org/poster/esr/ecr2019/C-1596/findings%20and%20procedure%20details
- **RA:** Smithuis R, Pijnappel R. "Differential of breast calcifications". Radiology Assistant, updated 2023-03-21. [O] https://radiologyassistant.nl/breast/calcifications/differential-of-breast-calcifications

---

## 1. Large rod-like vs fine linear(-branching)

**Verdict: PARTLY SUPPORTED.** The ≥0.5 mm threshold, the lucent centres, the radiation toward the nipple, bilaterality and age over 60 are all supported. "Often ≥1 mm" is **not** supported: that was the 4th-edition threshold, and the primary data show most rods are narrower than 1 mm. The fine-linear definition is supported word for word.

**Quotes:**
- **5th ed. (2013), via Pesce RSNA 2017 [O]:** large rod-like calcifications are "associated with ductal ectasia, may form solid or discontinuous smooth linear rods, most of which are 0.5 mm or larger in diameter."
- **5th ed., via Chile 2016 [O], citing the atlas (ref. 12):**
  - "Son calcificaciones lineales, lisas, habitualmente sin un centro radiolúcido ya que se forman en el interior del conducto (intraductales). Si es que la calcificación ocurre en la pared del conducto (periductales), podrían presentar un centro radiolúcido. Suelen ser mayores de 0,5 mm y ocasionalmente pueden ramificarse … suelen ser bilaterales … distribución ductal, radiada hacia el pezón, y son más frecuentes en mayores de 60 años."
  - Translation: smooth linear rods, usually without a lucent centre because they form inside the duct; they may have one when periductal; usually >0.5 mm; occasionally branching; usually bilateral; ductal distribution radiating toward the nipple; most frequent over age 60.
- **v2025 (6th ed.) form [O]:** "Associated with ductal ectasia, may form solid or discontinuous, smooth linear rods often with tapering ends." **The v2025 entry gives no diameter at all.**
- **RA [O]:** "usually > 1 mm in diameter", "may have lucent centers if the calcium is in the wall of the duct", "radiating toward the nipple and are usually bilateral", "most often seen in women older than 60 years". RA keeps the older 4th-edition figure.
- **Primary data, Graf O, Berg WA, Sickles EA. *AJR* 2013;200:299-303, doi:10.2214/AJR.12.9104 [A]:**
  - Prevalence was 239/7935 (3%).
  - "The mean width of the widest calcification was 0.6 (SD, 0.5) mm (median, 0.5 mm; range 0.2-3 mm)."
  - "Bilaterality was found in 131 of 163 women (80.4%)."
  - Periductal calcifications in 10.9% and branching in 10.9%; mean age 71.1 years.
  - Conclusion: the results "partially contradict the current description (size, diameter, and bilaterality …)" of the 4th edition, which required ≥1 mm.
  - "Only 8.5% ≥1 mm" appears in a search snippet only [S].
- **Fine linear or fine-linear branching:**
  - 5th ed., via Lucena ECR 2019 [O]: "thin, linear, irregular calcifications, which may be discontinuous and which are < 0.5 mm in caliber."
  - v2025 form [O]: "Thin, linear, irregular calcifications, which may be discontinuous and < 0.5 mm in caliber — occasionally, branching forms may be seen."

**What a reviewer may safely write:** "BI-RADS 5th ed. describes large rod-like calcifications as solid or discontinuous smooth rods, most ≥0.5 mm in diameter, and fine-linear calcifications as thin, irregular, often discontinuous and <0.5 mm in calibre. In a prospective series the widest rod averaged only 0.6 mm (median 0.5 mm; Graf et al., AJR 2013), so width alone separates the two classes only near 0.5 mm."

---

## 2. Coarse heterogeneous and dystrophic; PPV of coarse heterogeneous

**Verdict: Coarse heterogeneous SUPPORTED, verbatim. Dystrophic PARTLY SUPPORTED.** The 5th edition says "usually >1 mm". The parenthesis "(often >0.5 mm)" is the **4th-edition** threshold and should not be presented as 5th-edition wording. The PPV figures are supported, but they vary widely between series.

**Coarse heterogeneous:**
- **5th ed., via Lucena ECR 2019 [O]:** "irregular, conspicuous calcifications that are generally between 0.5 mm and 1 mm and tend to coalesce", "smaller than dystrophic calcifications". The same wording is in Pesce RSNA 2017 [O], which says "generally 0.5 mm–1 mm in diameter".
- **v2025 form [O]:** "…generally between 0.5 mm and 1 mm and tend to coalesce but are smaller than **coarse** calcifications". In v2025, dystrophic is folded into "coarse" and has no separate entry on the form.

**Dystrophic:**
- **5th ed., via Pesce RSNA 2017 [O]:** "Irregular shape, usually > 1 mm in diameter, often with lucent centers."
- **Chile 2016 [O]:** "Son frecuentes después de cirugía y radioterapia … suelen aparecer adyacentes a la cicatriz quirúrgica, de 3 a 5 años después de la intervención … usualmente mayores a 1 mm, toscas, irregulares, que tienden a coalescer."
- **4th edition and RA [O]:** "larger than 0.5 mm and often have a lucent center … seen in irradiated breast or following trauma."

**PPV of coarse heterogeneous:**

| Source | PPV | Access |
|---|---|---|
| 5th-ed. atlas figure (Pesce RSNA 2017) | 13%, category 4B | [O] |
| Chile 2016, single group | "cercano al 15%" | [O] |
| Burnside ES et al., *Radiology* 2007;242:388, doi:10.1148/radiol.2422052130 | 1/14 (7%) | [A] |
| Bent CK et al., *AJR* 2010;194:1378, doi:10.2214/ajr.09.3423 | 2/10 (20%) | [A] |
| Park GE et al., *AJR* 2019;213:710, doi:10.2214/ajr.18.20866 (n=469) | 31.7% | [A] |
| Metaxa L et al., *Br J Radiol* 2019;92:20190177 (PMC6849664) | 14/42 (33.3%) | [O] |

**What a reviewer may safely write:** "BI-RADS 5th ed. defines coarse heterogeneous calcifications as irregular, conspicuous, generally 0.5–1 mm, tending to coalesce and smaller than dystrophic calcifications, which are irregular, usually >1 mm and often lucent-centred, seen after surgery, trauma or irradiation. Published PPVs for coarse heterogeneous morphology range from about 7% to 33% (atlas figure about 13–15%)."

---

## 3. Suture calcifications

**Verdict: SUPPORTED.**

**Quotes:**
- **v2025 form [O]:** "Typically linear or tubular in appearance; when present, knots are frequently visible."
- **Chile 2016 [O], 5th ed.:** "Representan calcio depositado en material de sutura. Son calcificaciones lineales o tubulares que pueden presentar nudos. Estas calcificaciones son más frecuentes en pacientes que han sido sometidas a radioterapia", meaning more frequent after radiotherapy. The proposed mechanism is delayed resorption of catgut.
- **RA [O]:** "typically linear or tubular in appearance and knots are sometimes visible."
- **Peixoto AVB et al., ECR 2020 EPOS C-15250 [O]:** "linear or tubular and result from calcium deposits on chirurgical material." https://epos.myesr.org/poster/esr/ecr2020/C-15250/findings%20and%20procedure%20details

**What a reviewer may safely write:** "Suture calcifications are linear or tubular, often with visible knots (BI-RADS), and are seen after surgery, more often in the irradiated breast."

---

## 4. Vascular calcification vs suspicious linear calcification

**Verdict: PARTLY SUPPORTED.** All of the following are documented:
- the tram-track appearance;
- the association with a tubular structure;
- that early or one-wall calcification mimics intraductal calcification;
- that magnification or DBT, which shows the vessel, resolves the question.

What I did **not** find is a source that names "the tubular soft-tissue structure continuing beyond the calcified segment" or "finding the second wall" as *the* deciding sign. Sources say only that the calcification is "clearly associated with" a vessel or tubular structure.

**Quotes:**
- **v2025 form [O]:** "Parallel tracks or linear, tubular calcifications that are usually clearly associated with blood vessels." The 5th-ed. wording, via Pesce [O], omits "usually".
- **Chile 2016 [O]:** "trayectos paralelos o en «riel de tren» … que se asocian claramente a estructuras tubulares correspondientes al trayecto vascular. En ocasiones, cuando son incipientes o no se encuentran claramente en relación con un vaso, puede ser necesario magnificarlas … pueden ser continuas o discontinuas." Translation: when early, or not clearly related to a vessel, magnification may be needed.
- **RA [O]:** "If only one side of a vessel is calcified, the calcification may simulate intraductal calcification, but usually the diagnosis is straight forward."
- **Horvat JV et al., *RadioGraphics* 2019;39:307-18, doi:10.1148/rg.2019180124 (PMC6438361) [O]:** "Vascular calcifications appear as parallel lines associated with tubular structures that may or may not be continuous"; "The parallel orientation … or associated tubular vessels may be easier to identify at DBT."
- **Lai KC, Slanetz PJ, Eisenberg RL. "Linear breast calcifications", *AJR* 2012;199:W151 [S]:** vascular calcifications "within smaller vessels and those deposited only on one side of a vessel wall can appear intraductal and present a diagnostic dilemma". Magnification "often" helps.
- **Cohen Y. *AJR* 2017 letter, doi:10.2214/ajr.17.18068 [S]:** DBT can "identify the associated blood vessel with mural calcification not initially evident" on 2D.
- **Mordang JJ et al., *Med Phys* 2016, doi:10.1118/1.4943376 [A]:** "Breast arterial calcifications (BACs) are one of the most frequent false positives marked by CADe systems." See also Saxena 2005 in lit_S.

**What a reviewer may safely write:** "Vascular calcifications are parallel or tubular tracks clearly associated with a vessel (BI-RADS). Early or single-wall forms can mimic intraductal linear calcification. Radiologists resolve this by showing the associated tubular vessel, using magnification or DBT if needed (Radiology Assistant; Lai et al., AJR 2012; Horvat et al., RadioGraphics 2019). BACs are a leading CAD false positive (Mordang et al., 2016)."

---

## 5. Change over time: what "increasing" means; PPV of new/increasing vs stable

**Verdict: PARTLY SUPPORTED.**
- Supported: comparison with priors for new or increasing calcifications is standard.
- **No formal BI-RADS definition of "increasing" was found.** In the literature it means an increase in **number** (most often) or in **extent**.
- I found no source that includes "size/density" in the definition.
- No series gives a PPV for *stable* suspicious calcifications as a group. Lev-Toaff gives the share of cancers that were stable, which is not a PPV.

**Quotes and numbers:**
- **Horvat 2019 RadioGraphics [O]:** for probably benign calcifications under follow-up, a "suspicious change in morphology or an increase in the number of calcifications at follow-up imaging" leads to BI-RADS 4 and biopsy.
- **Demetri-Lewis A et al., *AJR* 2012;198:W325 [S]:** "suspicious (new, increasing in number, or pleomorphic)".
- **Kim KI et al., *Breast Cancer* 2016;23:471, doi:10.1007/s12282-015-0589-8 [A]:**
  - 67 excised calcification lesions with ≥2 prior digital mammograms; 29.9% were cancer.
  - "new appearance or increased extent of microcalcification … had positive predictive value of 54.8%."
  - "Shape or number change … without increased extent had less accurate predictive value", especially under age 50.
  - This study separates increase in extent from increase in number.
- **Metaxa 2019 [O]:**
  - 82 of 241 biopsied cases had priors.
  - New calcifications: 24/54 malignant (44.4%).
  - "progression in number and change in morphology": 8/28 (29%).
  - Overall PPV 28.6%. There was no stable group.
- **Lev-Toaff AS et al., *Radiology* 1994;192:153-6, doi:10.1148/radiology.192.1.8208928 [A]:**
  - Malignant calcifications were "stable for 8-63 months (mean, 25.4 months) in 26 patients (24.8%)".
  - IDC was found in 3/26 (12%) stable cases versus 29/79 (37%) "increasing or new" cases.
  - "Stability of indeterminate or suspicious microcalcifications is unreliable for exclusion of a diagnosis of malignancy."
- **Burnside 2007 [A]:** stability descriptors significantly stratified risk (P=.001). The abstract gives no per-group numbers.
- **Grimm LJ et al., *Radiology* 2019;292:77, doi:10.1148/radiol.2019182599 [A]:** only 74 of 404 DCIS had calcifications visible ≥6 months before biopsy. DCIS calcifications were larger at biopsy than benign ones (median 10 mm vs 6 mm). Growth rates are in literature.md.
- **Mordang JJ et al., *Breast Cancer Res Treat* 2018, doi:10.1007/s10549-017-4527-7 [A]:** screening sensitivity for calcifications was 45.5% at 99.5% specificity. 68.4% (n=177) of cancer-related calcifications that "could have been detected earlier" were invasive at diagnosis.
- **Hofvind group (Hovda T et al., *Eur Radiol* 2021, PMC7979605; *Acad Radiol* 2022) [A]:**
  - On informed review, 22% of screen-detected and 24% of interval cancers were "missed".
  - The abstracts do not break this down for calcifications. The most frequent prior finding was a mass or an asymmetry.

**What a reviewer may safely write:** "On comparison with priors, new calcifications, or calcifications increasing in number or extent, prompt biopsy. In published series new calcifications were malignant in about 44% (Metaxa 2019), and new or increased-extent calcifications in about 55% (Kim 2016). Stability does not exclude cancer: about 25% of malignant calcifications were stable for 8–63 months (Lev-Toaff 1994). BI-RADS gives no formal definition of 'increasing'."

---

## 6. Calcifications after breast-conserving surgery and radiotherapy

**Verdict: PARTLY SUPPORTED.**
- **Timing:** benign calcifications typically appear about 2–5 years after treatment, but the range is very wide (2–174 months).
- **Size:** dystrophic calcifications are usually >1 mm, but benign post-treatment calcifications are not always coarse. Benign clusters can look like suspicious microcalcifications.
- **Morphology:** recurrence calcifications are usually pleomorphic or linear and often resemble the primary. But one early series found that morphology did *not* reliably separate benign from malignant.
- **Timing as a cue:** the evidence conflicts on whether benign calcifications appear earlier or later than malignant ones.

**Quotes and numbers:**
- **RA [O]:** dystrophic calcifications "develop 3-5 years after treatment in about 30% of women."
- **Chile 2016 [O]:** dystrophic calcifications appear "de 3 a 5 años después de la intervención", adjacent to the scar.
- **StatPearls (Bell BM, Gossweiler M, NBK557567) [S]:** postoperative benign calcifications (dystrophic, rim, suture) seen "about 28% of the time within 6 to 12 months". I could not open the page because of a captcha.
- **Giess CS et al., *AJR* 2000;175:789, doi:10.2214/ajr.175.3.1750789 [A]:**
  - 53 new calcifications at the lumpectomy bed.
  - Median time to development: 23 months (range 2–174) for benign, 39 months (15–112) for malignant.
  - 29/53 (55%) were BI-RADS 2 and none recurred.
  - Of 9 rated BI-RADS 4/5, 6 (67%) were malignant.
  - "Most calcifications heralding recurrence appear suspicious on first presentation."
- **Rebner M et al., *Radiology* 1989;170:691, doi:10.1148/radiology.170.3.2492670 [A]:**
  - 10/152 (7%) developed suspect microcalcifications at the site; 4 malignant, 6 benign.
  - 17 developed "scattered, coarse, benign macrocalcifications".
  - "The morphologic appearance of the microcalcifications was similar in both malignant and benign disease, although the malignant calcifications tended to appear earlier." This contradicts Giess on timing.
- **Dershaw DD et al., *Cancer* 1997;79:1355 [A]:** in 22 calcified recurrences, linear forms were present in 68% and pleomorphic in 77%. "Recurrent tumors containing calcifications always contained some suspicious forms."
- **Günhan-Bilgen I, Oktay A. *Acta Radiol* 2007;48:390, doi:10.1080/02841850701199900 [A]:**
  - 5/5 recurrent calcifications "had morphologic features that were similar to those of the primary tumor".
  - 11/12 recurrences with microcalcifications had microcalcifications in the primary.
- **Majithia J et al., *Front Oncol* 2023;12:926396 (PMC9978799) [O]:**
  - Median onset of benign vs malignant post-treatment calcifications in three series: 24 vs 52, 23 vs 39 and 27 vs 41 months.
  - "Unless unequivocally benign, all post-therapy calcifications should be viewed with caution."

**What a reviewer may safely write:** "After breast conservation, benign dystrophic, fat-necrosis and suture calcifications commonly appear at or near the scar, typically within about 2–5 years (median about 2 years in series; RA cites about 30% of women at 3–5 years). Recurrences with calcification almost always contain suspicious (pleomorphic or linear) forms, often like the primary. But early benign clusters can look suspicious, so morphology is not a perfect discriminator."

---

## 7. Fat necrosis and oil cyst calcification

**Verdict: Mostly SUPPORTED. The "arc depending on projection" part is NOT FOUND.**
- The literature describes curvilinear or arc-like calcification as an **evolutionary stage**, a partially calcified wall before the rim is complete.
- I found no source attributing an incomplete arc to projection.
- The BI-RADS definition does say rim calcification is calcium "on the surface of a sphere", measured "when viewed on edge". That makes the projection effect geometrically plausible, but it is not stated anywhere I found.

**Quotes:**
- **v2025 form [O], rim:** "Appear as calcium deposited on the surface of a sphere (usually < 1 mm in thickness when viewed on edge)."
- **Majithia 2023 [O]:**
  - "The fibrous rim of an oil cyst may calcify over time forming a thin dense rim of calcification", "typically benign".
  - "leading to curvilinear or arc-like calcification and eventually progressing into a complete rim."
  - "Calcifications of early-stage fat necrosis may also appear fine and pleomorphic closely mimicking cancer … gradual coarsening with evolution into dystrophic calcifications."
  - "suspicious-looking calcifications must undergo tissue diagnosis."
- **Guirguis MS et al., *Insights Imaging* 2021;12:53 (PMC8058137) [O]:** suspicious features of fat necrosis include "coarse heterogeneous and even branching or pleomorphic calcifications". Suspicious calcifications "require image-guided biopsy".
- **Taboada JL et al., *AJR* 2009, doi:10.2214/ajr.08.1250:**
  - Abstract [A]: fat necrosis "ranges from typically benign to worrisome for malignancy".
  - Body text [S]: "linear and curvilinear calcifications developing early and central calcifications visualized later".

**What a reviewer may safely write:** "Rim ('eggshell') calcification around a lucent oil cyst is typically benign (BI-RADS rim). Early fat-necrosis calcification can be curvilinear or arc-like, coarse heterogeneous or even fine pleomorphic, and is biopsied when not clearly benign (Majithia 2023; Guirguis 2021)."

---

## 8. Pseudo-lesions and artefacts at the posterior edge of the CC view and the upper edge of the MLO view

**Verdict: PARTLY SUPPORTED.**
- **Pectoralis on CC:** about 30% is supported (32% in the original study), but FFDM data give about 24%.
- **Sternalis:** the statement's "a few %" is **WRONG for mammography**. On mammograms it is seen in about 0.01–0.02% of women. "A few %" applies only to anatomical and CT series.
- **Deodorant mimicking microcalcifications:** SUPPORTED.
- **Skin folds simulating clustered microcalcifications:** NOT FOUND. Skin folds are described as simulating masses or curvilinear densities.
- **Pectoral-muscle fibres on MLO as a named calcification mimic:** NOT FOUND.

**Quotes and numbers:**
- **Bassett LW et al., *Radiology* 1993;188:803, doi:10.1148/radiology.188.3.8351351 [A]:** in 1,000 bilateral screens, "the pectoral muscle was seen on 646 CC mammograms (32%)". This is the source of the "30% rule". The same paper gives the PNL criterion: CC depth within 1 cm of MLO depth in 79%.
- **Strohbach J et al., *J Med Radiat Sci* 2020, doi:10.1002/jmrs.404 [A]:** on 2,688 FFDM CC views, the pectoralis major was visible in "24.5% overall". The authors "could not replicate the '30% rule'".
- **Demirpolat G et al., *Diagn Interv Radiol* 2010;16:276 [O], PDF https://dirjournal.org/pdf/beb8919b-f013-4ea1-b1c8-40332e840fe1/articles/1305-3825.DIR.2733-09.2/Diagn%20Interv%20Radiol-16-276-En.pdf:**
  - Sternalis seen in "10 women out of the 52,930 examined … The prevalence of the sternalis muscle was 0.018%."
  - It was also seen on MLO in 3 of the 10, as an inferior density at the posterior edge continuous with the pectoralis.
  - The paper cites 4/32,000 (0.01%) for Bradley et al., *AJR* 1996;166:33.
  - It cites anatomical prevalence of 1.9–23.5% and 6.2% on CT.
- **Bradley FM et al., *AJR* 1996 [S]:** seen "as a rounded or irregular density on the craniocaudal mammogram along the sternal edge of the film".
- **Mesurolle B et al., *Eur J Radiol* 2014;83:279, doi:10.1016/j.ejrad.2013.10.015 [A]:** antiperspirant aluminium complexes "can produce radiopaque particles on mammography, mimicking microcalcifications"; "solid antiperspirants mimicking microcalcifications the most and roll-on antiperspirants the least."
- **Demetri-Lewis 2012 *AJR* [S]:** an axillary "cluster of pleomorphic densities" that disappeared after washing.
- **Thomas DR et al., *Clin Radiol* 1995 (PMID 7834981):** a soap artefact mimicking intramammary calcifications. Title only.
- **Skin folds [S, aggregator and posters only]:** "curvilinear densities simulating spiculated masses" and air-gap artefacts. These are not described as calcification mimics.

**What a reviewer may safely write:** "The pectoralis major is visible on roughly a quarter to a third of CC views (32% in Bassett 1993; 24.5% on FFDM in Strohbach 2020). The sternalis muscle is a rare medial CC pseudo-mass on mammography (about 0.01–0.02%). Antiperspirant particles in the axilla or skin folds can mimic microcalcifications."

---

## 9. Two-view correspondence by nipple distance

**Verdict: PARTLY SUPPORTED.**
- The arc / nipple-distance method is standard and published.
- **I found no published rule that fixes the tolerance at "within about 1 cm".**
- The well-known "1 cm" rule in mammography is the posterior-nipple-line *positioning* criterion (CC PNL within 1 cm of the MLO PNL), which is not a lesion-matching rule.
- Empirically, the arc method's error has a median of about 6 mm, and roughly 75% of pairs fall within about 11 mm.

**Quotes and numbers:**
- **Lorente-Ramos RM et al. "Triangulation and Additional Views in Mammography", *RadioGraphics* (2026 issue), doi:10.1148/rg.250096 [S; publisher page 403]:** measure "the finding's distance from the base of the nipple on the view on which it is seen. Then, on the other views, use this distance from the nipple to draw an arc. The finding is expected to be on a point of that arc."
- **Wang S et al., *BMC Med Imaging* 2025;25:322, doi:10.1186/s12880-025-01862-3 [A]:**
  - 711 patients: 499 calcification and 212 mass pairs.
  - Annular-band (arc) method: median absolute error "5.78 mm (IQR 2.44-10.71 mm)".
  - Straight strip: 4.59 mm (IQR 1.91–8.19).
  - Their geometric model: 3.03 mm (IQR 1.45–5.55).
  - The "~75% within ~11 mm" figure above is my reading of that IQR.
- **van Engeland S, Timp S, Karssemeijer N. *Med Phys* 2006, doi:10.1118/1.2230359 [A]:** CAD linking used "the difference in the radial distance from the candidate regions to the nipple" among other features. Correct link in 82% of 412 cases.
- **PNL 1 cm rule:** Bassett 1993 [A], as above. The UCLA positioning page [S] says "the length of the PNL should be within 1 cm from that of the MLO view".

**What a reviewer may safely write:** "Radiologists locate a finding in the other view along an arc at the same nipple distance. The error of this rule has a median of about 6 mm (IQR about 2.4–10.7 mm; Wang et al. 2025), so a tolerance of about 1 cm captures most but not all true pairs. No guideline fixes that tolerance."

---

## 10. Amorphous calcifications: wording and detectability

**Verdict: Wording SUPPORTED. Detectability PARTLY SUPPORTED.**
- Amorphous calcifications are described as frequently overlooked and poorly detected by older CAD, and they dominate missed malignant calcifications in one small series.
- A digital-CAD study contradicts the CAD finding.
- "Below individual-particle detection" is implied by the definition ("a more specific particle shape cannot be determined"). Only one source (Chile 2016) adds "cannot be counted" and "<0.1 mm", and it gives no reference for that.

**Quotes:**
- **5th ed., via Lucena ECR 2019 [O] and Pesce RSNA 2017 [O]:** "so small and/or hazy in appearance that a more specific particle shape cannot be determined."
- **v2025 form [O]:** "So small and/or hazy/formless in appearance that a more specific particle shape cannot be determined."
- **Chile 2016 [O]:** "tan pequeñas (menores a 0,1 mm) que no es posible contarlas ni determinar su forma", meaning so small (<0.1 mm) that they cannot be counted nor their shape determined. PPV "aproximadamente un 20%", category 4B.
- **Soo MS et al., *AJR* 2005;184:887, doi:10.2214/ajr.184.3.01840887 [A]:**
  - Amorphous calcifications have "a 20% likelihood of being malignant and … are frequently overlooked on mammography."
  - CAD (film era) case sensitivity was 43/85 (51%), image sensitivity 59/146 (40%), and 57% for malignant cases. This compares with 86–99% reported for malignant calcifications overall.
- **Ha SM et al., *J Korean Soc Radiol* 2017;76:251, doi:10.3348/jksr.2017.76.4.251 [O]:**
  - Among 43 malignant calcifications previously read as benign, the most frequent prior finding was "amorphous morphology (n = 26, 60%)".
  - In the misinterpreted or overlooked subgroup it was 6/10 (60%).
- **Woo OH et al., *Radiology* 2025, doi:10.1148/radiol.242408 [A]:** AI missed 154/1097 cancers. Amorphous microcalcifications were a reason in 5 cases.
- **Counter-evidence: Scaranelo AM et al., *Br J Radiol* 2012, doi:10.1259/bjr/31850970 [A]:** FFDM direct CAD marked 36/36 cancers presenting as amorphous calcifications and 80% (60/75) of benign ones.
- **Birdwell RL et al., *Radiology* 2001;219:192 [A]:** 35/115 (30%) of missed cancers were calcifications. The abstract does not break this down for amorphous.

**What a reviewer may safely write:** "BI-RADS defines amorphous calcifications as 'so small and/or hazy in appearance that a more specific particle shape cannot be determined'. They are described as frequently overlooked. Film-era CAD detected only about half (Soo et al., AJR 2005), and they were the commonest morphology among malignant calcifications initially misread as benign in one small series (Ha et al. 2017). Digital CAD performed much better in one study (Scaranelo 2012)."

---

## Items in the statements that are wrong or unverifiable

1. **#1, "often ≥1 mm" for large rod-like calcifications: wrong as a 5th-edition statement.** The 5th edition says "most … 0.5 mm or larger". ≥1 mm was the 4th-edition criterion. Graf 2013 found a median width of 0.5 mm and a mean of 0.6 mm. v2025 drops the diameter entirely.
2. **#2, "(often >0.5 mm)" for dystrophic: mixes editions.** >0.5 mm is the 4th-edition and RA wording; the 5th edition says "usually >1 mm". In v2025, dystrophic is merged into "coarse", and coarse heterogeneous is now "smaller than coarse calcifications".
3. **#4, "second wall" or "vessel continuing beyond the calcified segment" as *the* sign: unverified in that wording.** Sources say only "clearly associated with blood vessels / tubular structures", with magnification or DBT used to show the vessel.
4. **#5, a formal definition of "increasing" as number and/or extent (and size/density): not found in BI-RADS.** Usage is mainly "increase in number" and sometimes "extent". I found no PPV for stable suspicious calcifications as a group; Lev-Toaff gives the share of cancers that were stable.
5. **#6, "distinction rests on morphology": only partly true.** Rebner 1989 found benign and malignant post-lumpectomy microcalcifications morphologically similar. Timing evidence conflicts: Rebner says malignant calcifications appear earlier, while Giess and others say benign ones do. Benign post-treatment calcifications are not always coarse.
6. **#7, an incomplete rim "depending on projection": not found.** The literature describes arc-like calcification as a stage of evolution.
7. **#8, sternalis "in a few %": wrong for mammography.** The figure is 0.01–0.02% (Bradley 1996; Demirpolat 2010); a few % holds only for anatomical and CT series. Pectoralis on CC is 32% in the film era but 24.5% on FFDM. **Skin folds simulating clustered microcalcifications: not found.** **Pectoral-muscle fibres on MLO as a named mimic: not found.**
8. **#9, a "within about 1 cm" tolerance: no guideline found.** The 1 cm rule in the literature is the PNL positioning criterion. The empirical arc error is median 5.8 mm with an IQR up to 10.7 mm.
9. **#10, the "<0.1 mm" size for amorphous calcifications: single, unreferenced source** (Chile 2016). The detectability claims rest on a few small or older studies and are partly contradicted by digital CAD (Scaranelo 2012).
10. **Access limits:** I did not see the ACR atlas text itself. 5th-edition wording comes from secondary quotations (Pesce RSNA exhibit, Lucena ECR poster, Chile 2016 review). v2025 wording comes from the official ACR summary form. AJR and RadioGraphics body-text quotes marked [S] were not opened.
