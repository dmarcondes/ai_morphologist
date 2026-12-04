# PROBLEM

**Images.** Screening mammograms, as uint16 arrays of the original 12-bit intensities, with metadata `pixel_size_mm`, `view`, `round`, `rows`, `cols`. Each woman has four images of one breast: CC and MLO, at the recent screening and at the previous one, about two years earlier (`CC_recent`, `MLO_recent`, `CC_prior`, `MLO_prior`).

**Targets.** Two radiologists, in consensus, painted the **microcalcifications** and outlined every **suspicious region** (BI-RADS 4–5). In `<image>_target.npz`:

- `mc_mask`: a boolean mask of the painted microcalcifications;
- `mc`: one row `[y, x, area_px]` per painted microcalcification;
- `region_mask`: a boolean mask of the suspicious regions.

The masks were extracted from annotated screenshots and registered to the image; the residual offset is about 1 pixel.

**What the targets are.**

- The regions, and whether a woman has one, are the radiologists' judgement of suspicion, not biopsy results. They are what is sought, and what your errors are counted on.
- The paint is evidence of where calcifications are, not a complete or exact map of them. The radiologists painted with a brush on a screenshot, so the paint is larger than the calcification and one stroke can cover several; dabs of a few pixels can be marks of the annotation with nothing beneath. Apart from such dabs, paint marks calcium the radiologists saw: a painted calcification your operator does not find is for your model to explain. Where there is no paint there can still be calcium: bright objects near the skin line, and some isolated ones, were often left unpainted. No error is counted on the paint.

**The phenomenon.**

- *The study.* Women from a screening population, in two groups of equal size (not the proportion found in screening): women whose recent mammograms were read as normal or benign, and women with at least one group of calcifications judged suspicious (BI-RADS 4–5) in the recent mammograms. The previous mammograms of every woman were read as normal or benign. The radiologists painted calcifications, benign or suspicious, in both groups, on a screenshot of the image, and drew a circle around each group they judged suspicious; `region_mask` is the inside of those circles. So a suspicious region here is a group of calcifications, not a mass.
- *How the image forms.* A mammogram is an X-ray projection of the compressed breast. Brightness reflects the attenuation summed along each ray. Calcium salts attenuate X-rays far more than fat or fibroglandular tissue, so calcifications appear as bright objects, from grains under 0.1 mm, at the limit of what the detector resolves, to coarse bodies of several millimetres and calcified vessel walls centimetres long. They are seen through overlapping glandular tissue, fibres, ducts and vessels, which form a textured background, with detector blur and quantum noise on top. CC and MLO are two projections of the same breast at different angles.
- *What calcifications are.* They are deposits in the breast's ducts, lobules, stroma, vessels and skin.
  - Benign processes make characteristic forms: skin calcifications (often with a lucent centre), vascular ones (parallel tracks along a vessel), coarse "popcorn" calcifications in fibroadenomas, large rod-like ones in secretory disease, rim or eggshell calcifications in fat necrosis and cysts, round or punctate ones, and milk of calcium (sediment in cysts that looks different in CC and MLO).
  - Suspicious calcifications are usually small and irregular: amorphous, coarse heterogeneous, fine pleomorphic, and fine linear or fine linear branching. The last mark calcified necrosis inside ducts, typical of ductal carcinoma in situ.
  - Distribution matters as much as form. Diffuse, scattered calcifications in both breasts are usually benign. Grouped, linear or segmental ones, which follow a duct and its branches, raise suspicion.
  - Time matters too. New or increasing calcifications are more suspicious than ones stable for years.

**Literature.** Search the web for the phenomenon, not for methods: the radiology of breast calcifications (the BI-RADS lexicon of their form and distribution), their pathology (how they form in benign and malignant tissue), and the physics of how a mammogram forms.

**Task.** An operator `operators/final/operator.py` with a function `run(unit)` that receives one woman's four images and their metadata, and returns for each image:

- `mc`: one row `[y, x, score]` per calcification found;
- `region_labels`: an integer image of the suspicious regions (0 is background, k is region k);
- `region_scores`: one score per region;
- `mc_threshold` and `region_threshold`: outputs at or above the threshold are your answer.

**The goal.**

- Find every calcification in the four images, benign or suspicious, and no false one, as your model of the image says calcium appears, not as the radiologists' paint marks it. This is not counted: the referees judge it against the images and against the paint, read as described above.
- From the calcium you find, reach zero error on the test set:
  1. every suspicious region found, with no false region;
  2. every woman diagnosed correctly: a woman is diagnosed with a suspicious region when your answer has at least one region on her recent images.

**What is an error** (on the test set). Only regions and women are counted. The four kinds of error below are counted and reported separately and are never added together: they measure different things and are correlated. The most important is a woman with a suspicious region left undiagnosed.

1. **Regions**, on the recent images. A target region is found if the centroid of one of your answer's regions lies inside it or within 2 mm of it (an answer region is matched to the target nearest its centroid). Each target can be found by only one answer region, and each answer region can find only one target; when several could find the same target, the one with the highest score gets it. Errors: target regions not found, and answer regions that found none.
2. **Women.** Errors: women with a suspicious region for whom your answer has no region on the recent images, and women without one for whom it has at least one. A missed woman weighs more than a false one.

**Data.**

- 38 women with images and targets are yours (`data/`): 19 with suspicious regions, 19 without. The form of an operator and the libraries are in `tools/README.md`.
- 60 women are the sealed test set: 30 with, 30 without. Your final operator is run on them once, after you finish, and its errors are counted.

**Means.** You can start other agents, which use Opus 5.5.

**Computation.**

- The machine has 12 cores and 15 GB of RAM, shared by everything the lab runs.
- The final operator must process one woman in at most 30 minutes, in a single process, with at most 4 GB of memory.

**Blocked:** any public copy of this dataset or of its annotations.
