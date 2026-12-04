# References checked (2026-11-29)

Status key: "full text seen" = I opened and read (parts of) the work itself; "abstract or record only" = only the publisher/index record and/or abstract was seen (directly or as quoted by the search engine from the publisher page); "not found".
No dataset of landmine imagery or annotations was searched for, opened or used.

1. **S. Di Zenzo**, "A note on the gradient of a multi-image", *Computer Vision, Graphics, and Image Processing* 33(1):116–125, January 1986.
   - DOI: 10.1016/0734-189X(86)90223-9 (https://doi.org/10.1016/0734-189X(86)90223-9). Record confirmed via Crossref.
   - Status: abstract or record only (ScienceDirect blocked the direct fetch; abstract text seen through the search engine's copy of the ScienceDirect page).
   - Note: The abstract proposes treating a multi-image as a vector field and using its tensor gradient, with explicit formulas for the direction of maximum rate of change and that maximum rate; the specific "principal axis of the summed outer products of channel gradients" wording was not checked against the full text.

2. **J. Bigün and G. H. Granlund**, "Optimal orientation detection of linear symmetry", in *Proceedings of the First International Conference on Computer Vision (ICCV)*, London, June 8–11, 1987, IEEE Computer Society Press, pp. 433–438.
   - URL (author copy): https://www2.hh.se/staff/josef/publ/publications/bigun87london.pdf. DOI: not confirmed.
   - Status: full text seen (author's typeset version, 17 pp., with footnote giving the proceedings record and pp. 433–438).
   - Note: Shows that least-squares orientation estimation in a neighbourhood reduces to an eigenvalue problem for a 2x2 (n x n) matrix of gradient/spectral moments, and in 2-D gives the orientation in double-angle form, 2φ0 = arg z with z = J22 − J11 + i·2J12 (eqs. 14–15), plus eigenvalue-based certainty measures.

3. **W. Förstner and E. Gülch**, "A fast operator for detection and precise location of distinct points, corners and centres of circular features", in *Proceedings of the ISPRS Intercommission Conference (Workshop) on Fast Processing of Photogrammetric Data*, Interlaken, Switzerland, June 1987, pp. 281–305.
   - URL: https://www.ipb.uni-bonn.de/pdfs/Forstner1987Fast.pdf. DOI: none / not confirmed.
   - Status: full text seen (scanned 25-page PDF; header reads "ISPRS Intercommission Workshop, Interlaken, June 1987"). Page range 281–305 taken from citing sources and Förstner's own list; it matches the 25-page scan but is not printed on the pages I viewed.
   - Note: The point-location model weights each pixel by the outer product of the grey-value gradient, ∇g∇gᵀ = [[g_r², g_r g_c], [g_r g_c, g_c²]] (eq. 8b), and sums these into the normal-equation matrix, i.e. the structure tensor.

4. **G. H. Granlund**, "In search of a general picture processing operator", *Computer Graphics and Image Processing* 8(2):155–173, October 1978.
   - DOI: 10.1016/0146-664X(78)90047-3. Record confirmed via Crossref.
   - Status: abstract or record only (abstract seen through the search engine's copy of the ScienceDirect page).
   - Note: The abstract describes an operator that maps one complex-valued field to another, implemented with Fourier methods and arranged in a hierarchy; I could not see enough to confirm that the paper introduces the double-angle representation of orientation.

5. **G. Loy and A. Zelinsky**, "Fast radial symmetry for detecting points of interest", *IEEE Transactions on Pattern Analysis and Machine Intelligence* 25(8):959–973, August 2003.
   - DOI: 10.1109/TPAMI.2003.1217601. Repository record: http://hdl.handle.net/1885/86540.
   - Status: abstract or record only (ANU repository record and abstract).
   - Note: The abstract presents a transform that uses local radial symmetry to highlight points of interest and runs in real time; the abstract I saw does not mention gradient voting or a set of radii, so I could not confirm the stated use from the TPAMI paper. Search snippets attribute gradient-based votes at each radius n to the ECCV 2002 version, doi:10.1007/3-540-47969-4_24, which I did not open.

6. **B. Epstein and M. Sobel**, "Life testing", *Journal of the American Statistical Association* 48(263):486–502, September 1953.
   - DOI: 10.1080/01621459.1953.10483488. JSTOR: https://www.jstor.org/stable/2281004. Record confirmed via Crossref.
   - Status: abstract or record only (record only; no abstract seen, publisher page returned 403).
   - Note: Not enough seen to confirm the stated use. A secondary source (Springer reliability chapter) describes it as estimating the exponential mean life from type-II censored data.

7. **K. S. Lomax**, "Business failures: another example of the analysis of failure data", *Journal of the American Statistical Association* 49(268):847–852, December 1954.
   - DOI: 10.1080/01621459.1954.10501239. Record confirmed via Crossref.
   - Status: abstract or record only (abstract seen through the search engine's copy of the Taylor & Francis page).
   - Note: The abstract reports monotonically decreasing conditional failure probabilities for businesses, fitted by "exponential and hyperbolic functions". The hyperbolic form is the law now called Lomax / Pareto type II, but that naming does not appear in what I saw.

8. **A. P. Dempster, N. M. Laird and D. B. Rubin**, "Maximum likelihood from incomplete data via the EM algorithm", *Journal of the Royal Statistical Society, Series B (Methodological)* 39(1):1–38, 1977 (with discussion; the paper alone is pp. 1–22).
   - DOI: 10.1111/j.2517-6161.1977.tb01600.x. Full text (JSTOR copy) at https://web.mit.edu/6.435/www/Dempster77.pdf.
   - Status: full text seen.
   - Note: Introduces the EM algorithm with monotone-likelihood and convergence theory, and states that "The EM algorithm is easily modified to produce the posterior mode ... in place of the maximum likelihood estimate" by adding the log prior at the M-step (Section 2; keyword "posterior mode").

9. **M. Ayer, H. D. Brunk, G. M. Ewing, W. T. Reid and E. Silverman**, "An empirical distribution function for sampling with incomplete information", *Annals of Mathematical Statistics* 26(4):641–647, December 1955.
   - DOI: 10.1214/aoms/1177728423 (open access at Project Euclid).
   - Status: abstract or record only (Project Euclid abstract seen via search; the PDF download returned an HTML page instead of the PDF).
   - Note: For independent binomial trials whose probabilities are known to satisfy p1 ≥ p2 ≥ … ≥ pn, the paper gives the maximum likelihood estimates. The abstract does not name the pool-adjacent-violators procedure; that attribution comes from citing literature.

10. **B. G. Lindsay**, "Composite likelihood methods", in *Statistical Inference from Stochastic Processes* (N. U. Prabhu, ed. — editor not confirmed), *Contemporary Mathematics* vol. 80, American Mathematical Society, Providence, RI, 1988, pp. 221–239.
    - DOI: 10.1090/conm/080/999014. Record confirmed via Crossref (title, author, series, book title, pages, year).
    - Status: abstract or record only (record only).
    - Note: Not enough seen to confirm content directly. Varin et al. (2011, item 11) credit this paper with coining the term "composite likelihood" for products of marginal or conditional likelihoods.

11. **C. Varin, N. Reid and D. Firth**, "An overview of composite likelihood methods", *Statistica Sinica* 21(1):5–42, 2011.
    - URL: https://www3.stat.sinica.edu.tw/sstest/oldpdf/A21n11.pdf (journal page https://www3.stat.sinica.edu.tw/sstest/j21n1/j21n11/j21n11.html). DOI: not confirmed (none found).
    - Status: full text seen.
    - Note: Section 2 gives Godambe-information asymptotics and surveys ways to adjust the composite likelihood ratio statistic: Geys et al.'s division by the mean eigenvalue, a Satterthwaite adjustment with "effective degrees of freedom", Chandler & Bate's stretching, and vertical rescaling (Pace, Salvan and Sartori). I did not find the phrase "effective number of independent units". A rescaling or adjustment of the composite likelihood is supported; that exact framing is not.

12. **P. J. Clark and F. C. Evans**, "Distance to nearest neighbor as a measure of spatial relationships in populations", *Ecology* 35(4):445–453, October 1954.
    - DOI: 10.2307/1931034.
    - Status: abstract or record only (record only; Wiley page returned 403).
    - Note: Not enough seen to confirm the stated use from the paper itself. Secondary sources describe it as introducing the ratio of observed to expected mean nearest-neighbour distance as a measure of departure from randomness toward clustering or regularity.

13. **A. Desolneux, L. Moisan and J.-M. Morel**, "Meaningful alignments", *International Journal of Computer Vision* 40(1):7–23, 2000.
    - DOI: 10.1023/A:1026593302236. Author copy: https://desolneux.perso.math.cnrs.fr/papers/DMM_Align_00.pdf.
    - Status: full text seen.
    - Note: Defines a geometric event (an alignment) as meaningful when its expected number of occurrences in a random image (the number of false alarms) is small (the Helmholtz principle). Here, however, the background model is a fixed a priori one: gradient directions are i.i.d. uniform. It is not estimated from the image, so the "estimated from the image itself" part of the stated use is not supported by this paper.

14. **J. O. Berger**, *Statistical Decision Theory and Bayesian Analysis*, 2nd ed., Springer Series in Statistics, Springer-Verlag, New York, 1985, xvi+618 pp. ISBN 978-0-387-96098-2.
    - DOI: 10.1007/978-1-4757-4286-2.
    - Status: abstract or record only (Springer record only).
    - Note: Not enough seen to confirm the stated use. I did not see the relevant section, though the book has a Chapter 4 "Bayesian Analysis", pp. 118–307, which includes Bayesian decision theory and testing. Secondary sources attribute the result that, under 0-1 (0-K) loss, the Bayes test picks the hypothesis with the larger posterior probability to Berger's treatment.

15. **G. Casella and R. L. Berger**, *Statistical Inference*, 2nd ed., Duxbury (Wadsworth Group / Thomson Learning), Pacific Grove, CA, 2002. ISBN 0-534-24312-6.
    - DOI/URL: none (no DOI). Record from the copyright page as quoted by booksellers and library listings.
    - Status: abstract or record only.
    - Note: Not seen directly. Wikipedia and the official solutions manual cite Theorem 2.1.10 (p. 54) as the probability integral transformation: if X has continuous cdf F_X, then F_X(X) ~ Uniform(0,1).

16. **K. V. Mardia and P. E. Jupp**, *Directional Statistics*, John Wiley & Sons, Chichester, 2000 (Wiley Series in Probability and Statistics). ISBN 0-471-95333-4. Wiley Online Library metadata gives 1999, but the printed copyright page reads 2000.
    - DOI: 10.1002/9780470316979.
    - Status: full text seen (front matter, contents and opening of Chapter 1 only, from the publisher's sample PDF: https://content.e-bookshelf.de/media/reading/L-571456-4cecb1910d.pdf).
    - Note: Section 1.1 states "The standard way of handling axial data is to convert them to circular data by 'doubling the angles', i.e. transforming θ to 2θ". The contents list the von Mises distribution in Sections 3.5 and 4.5 and Chapter 7 (those sections not read).

17. **A. Gelman, J. B. Carlin, H. S. Stern, D. B. Dunson, A. Vehtari and D. B. Rubin**, *Bayesian Data Analysis*, 3rd ed., Chapman & Hall/CRC (Texts in Statistical Science), Boca Raton, FL, 2013. ISBN 978-1-4398-4095-5.
    - DOI: 10.1201/b16018. Authors' free electronic edition: http://www.stat.columbia.edu/~gelman/book/BDA3.pdf.
    - Status: full text seen (authors' electronic edition, errors fixed to Feb 2025).
    - Note: Section 1.3 defines the posterior predictive distribution p(ỹ|y) = ∫ p(ỹ|θ) p(θ|y) dθ (eq. 1.4). Section 2.6 shows Gamma-Poisson conjugacy, with posterior Gamma(α + nȳ, β + n) and negative-binomial predictive. It also shows Gamma conjugacy for the exponential rate, with posterior Gamma(α+1, β+y) for one observation, where Gamma(α, β) acts like α−1 exponential observations with total waiting time β.

18. **T. Lindeberg**:
    (a) *Scale-Space Theory in Computer Vision*, Kluwer Academic Publishers, Dordrecht/Boston, 1994 (Springer/Kluwer International Series in Engineering and Computer Science, vol. 256). DOI: 10.1007/978-1-4757-6465-9. Status: abstract or record only.
    (b) "Feature detection with automatic scale selection", *International Journal of Computer Vision* 30(2):79–116, 1998. DOI: 10.1023/A:1008045108935. Author copy: https://people.kth.se/~tony/papers/cvap198.pdf. Status: full text seen (author's revised technical-report version, ISRN KTH/NA/P-96/18-SE).
    - Note (b): Proposes that local extrema over scales of γ-normalized Gaussian scale-space derivatives indicate interesting structures and their characteristic scale, and uses this for automatic scale selection in feature detection, e.g. blobs and corners. The 1994 book was not opened.

19. **A. Nikulin, T. S. de Smet, J. Baur, W. D. Frazer and J. C. Abramowitz**, "Detection and identification of remnant PFM-1 'Butterfly Mines' with a UAV-based thermal-imaging protocol", *Remote Sensing* 10(11):1672, 2018 (published 23 October 2018). Note that the first author's given name is Alex, not "J."
    - DOI: 10.3390/rs10111672.
    - Status: full text seen (article PDF only; no dataset accessed).
    - Note: The paper reports that the plastic PFM-1 mines "begin the day cooler than their host environment, rapidly rise in temperature after direct heating from the sun relative to background, and subsequently equilibrate with their environment by midday". Citing earlier work, it gives an optimal detection window of 30–120 min after sunrise and sunset for differential apparent thermal inertia, and 12:00–14:00 for raw thermal images.

20. **FLIR Systems (FLIR Commercial Systems, Goleta, CA)**, *FLIR Camera Adjustments – Boson Application Note*, Document No. 102-2013-100-01, Version 221, issue date September 2018. Page footers read "Rev220, June 2018".
    - URL: https://groupgets-files.s3.amazonaws.com/boson/documents/FLIR_Camera_Adjustments_Boson_r221.pdf (third-party mirror of the FLIR document; I did not find an official flir.com URL). A related Tau 2/Quark note, "LWIR Video Camera Adjustments", is listed on https://oem.flir.com/products/tau-2/GetResourcesSupportDocuments/ but I did not open it.
    - Status: full text seen.
    - Note: The AGC builds a "transfer function" mapping 16-bit (14-bit-integer) data to 8-bit. In Plateau Equalization, the clipped cumulative histogram of the current scene is the mapping function, which "creates a non-linear mapping function that distorts the correlation between physical temperature of the scene and level of grey". The mapping is updated as the scene changes, with a Damping Factor that sets the update rate. So it is scene-adaptive and temporally smoothed, not strictly independent from one frame to the next.

---

## BibTeX (works whose existence and record were confirmed)

```bibtex
@article{DiZenzo1986,
  author  = {Di Zenzo, Silvano},
  title   = {A note on the gradient of a multi-image},
  journal = {Computer Vision, Graphics, and Image Processing},
  volume  = {33},
  number  = {1},
  pages   = {116--125},
  year    = {1986},
  doi     = {10.1016/0734-189X(86)90223-9}
}

@inproceedings{BigunGranlund1987,
  author    = {Big{\"u}n, Josef and Granlund, G{\"o}sta H.},
  title     = {Optimal orientation detection of linear symmetry},
  booktitle = {Proceedings of the First International Conference on Computer Vision (ICCV)},
  address   = {London},
  publisher = {IEEE Computer Society Press},
  pages     = {433--438},
  year      = {1987},
  url       = {https://www2.hh.se/staff/josef/publ/publications/bigun87london.pdf}
}

@inproceedings{ForstnerGulch1987,
  author    = {F{\"o}rstner, Wolfgang and G{\"u}lch, Eberhard},
  title     = {A fast operator for detection and precise location of distinct points, corners and centres of circular features},
  booktitle = {Proceedings of the ISPRS Intercommission Conference on Fast Processing of Photogrammetric Data},
  address   = {Interlaken, Switzerland},
  pages     = {281--305},
  year      = {1987},
  url       = {https://www.ipb.uni-bonn.de/pdfs/Forstner1987Fast.pdf}
}

@article{Granlund1978,
  author  = {Granlund, G{\"o}sta H.},
  title   = {In search of a general picture processing operator},
  journal = {Computer Graphics and Image Processing},
  volume  = {8},
  number  = {2},
  pages   = {155--173},
  year    = {1978},
  doi     = {10.1016/0146-664X(78)90047-3}
}

@article{LoyZelinsky2003,
  author  = {Loy, Gareth and Zelinsky, Alexander},
  title   = {Fast radial symmetry for detecting points of interest},
  journal = {IEEE Transactions on Pattern Analysis and Machine Intelligence},
  volume  = {25},
  number  = {8},
  pages   = {959--973},
  year    = {2003},
  doi     = {10.1109/TPAMI.2003.1217601}
}

@article{EpsteinSobel1953,
  author  = {Epstein, Benjamin and Sobel, Milton},
  title   = {Life testing},
  journal = {Journal of the American Statistical Association},
  volume  = {48},
  number  = {263},
  pages   = {486--502},
  year    = {1953},
  doi     = {10.1080/01621459.1953.10483488}
}

@article{Lomax1954,
  author  = {Lomax, K. S.},
  title   = {Business failures: another example of the analysis of failure data},
  journal = {Journal of the American Statistical Association},
  volume  = {49},
  number  = {268},
  pages   = {847--852},
  year    = {1954},
  doi     = {10.1080/01621459.1954.10501239}
}

@article{DempsterLairdRubin1977,
  author  = {Dempster, A. P. and Laird, N. M. and Rubin, D. B.},
  title   = {Maximum likelihood from incomplete data via the {EM} algorithm},
  journal = {Journal of the Royal Statistical Society. Series B (Methodological)},
  volume  = {39},
  number  = {1},
  pages   = {1--38},
  year    = {1977},
  note    = {With discussion},
  doi     = {10.1111/j.2517-6161.1977.tb01600.x}
}

@article{Ayer1955,
  author  = {Ayer, Miriam and Brunk, H. D. and Ewing, G. M. and Reid, W. T. and Silverman, Edward},
  title   = {An empirical distribution function for sampling with incomplete information},
  journal = {Annals of Mathematical Statistics},
  volume  = {26},
  number  = {4},
  pages   = {641--647},
  year    = {1955},
  doi     = {10.1214/aoms/1177728423}
}

@incollection{Lindsay1988,
  author    = {Lindsay, Bruce G.},
  title     = {Composite likelihood methods},
  booktitle = {Statistical Inference from Stochastic Processes},
  series    = {Contemporary Mathematics},
  volume    = {80},
  publisher = {American Mathematical Society},
  address   = {Providence, RI},
  pages     = {221--239},
  year      = {1988},
  doi       = {10.1090/conm/080/999014}
}

@article{VarinReidFirth2011,
  author  = {Varin, Cristiano and Reid, Nancy and Firth, David},
  title   = {An overview of composite likelihood methods},
  journal = {Statistica Sinica},
  volume  = {21},
  number  = {1},
  pages   = {5--42},
  year    = {2011},
  url     = {https://www3.stat.sinica.edu.tw/sstest/oldpdf/A21n11.pdf}
}

@article{ClarkEvans1954,
  author  = {Clark, Philip J. and Evans, Francis C.},
  title   = {Distance to nearest neighbor as a measure of spatial relationships in populations},
  journal = {Ecology},
  volume  = {35},
  number  = {4},
  pages   = {445--453},
  year    = {1954},
  doi     = {10.2307/1931034}
}

@article{DesolneuxMoisanMorel2000,
  author  = {Desolneux, Agn{\`e}s and Moisan, Lionel and Morel, Jean-Michel},
  title   = {Meaningful alignments},
  journal = {International Journal of Computer Vision},
  volume  = {40},
  number  = {1},
  pages   = {7--23},
  year    = {2000},
  doi     = {10.1023/A:1026593302236}
}

@book{Berger1985,
  author    = {Berger, James O.},
  title     = {Statistical Decision Theory and Bayesian Analysis},
  edition   = {2nd},
  series    = {Springer Series in Statistics},
  publisher = {Springer-Verlag},
  address   = {New York},
  year      = {1985},
  doi       = {10.1007/978-1-4757-4286-2}
}

@book{CasellaBerger2002,
  author    = {Casella, George and Berger, Roger L.},
  title     = {Statistical Inference},
  edition   = {2nd},
  publisher = {Duxbury},
  address   = {Pacific Grove, CA},
  year      = {2002},
  isbn      = {0-534-24312-6}
}

@book{MardiaJupp2000,
  author    = {Mardia, Kanti V. and Jupp, Peter E.},
  title     = {Directional Statistics},
  series    = {Wiley Series in Probability and Statistics},
  publisher = {John Wiley \& Sons},
  address   = {Chichester},
  year      = {2000},
  isbn      = {0-471-95333-4},
  doi       = {10.1002/9780470316979}
}

@book{GelmanBDA3,
  author    = {Gelman, Andrew and Carlin, John B. and Stern, Hal S. and Dunson, David B. and Vehtari, Aki and Rubin, Donald B.},
  title     = {Bayesian Data Analysis},
  edition   = {3rd},
  series    = {Texts in Statistical Science},
  publisher = {Chapman \& Hall/CRC},
  address   = {Boca Raton, FL},
  year      = {2013},
  isbn      = {978-1-4398-4095-5},
  doi       = {10.1201/b16018}
}

@book{Lindeberg1994,
  author    = {Lindeberg, Tony},
  title     = {Scale-Space Theory in Computer Vision},
  series    = {The Kluwer International Series in Engineering and Computer Science},
  volume    = {256},
  publisher = {Kluwer Academic Publishers},
  address   = {Dordrecht},
  year      = {1994},
  doi       = {10.1007/978-1-4757-6465-9}
}

@article{Lindeberg1998,
  author  = {Lindeberg, Tony},
  title   = {Feature detection with automatic scale selection},
  journal = {International Journal of Computer Vision},
  volume  = {30},
  number  = {2},
  pages   = {79--116},
  year    = {1998},
  doi     = {10.1023/A:1008045108935}
}

@article{Nikulin2018,
  author  = {Nikulin, Alex and de Smet, Timothy S. and Baur, Jasper and Frazer, William D. and Abramowitz, Jacob C.},
  title   = {Detection and identification of remnant {PFM-1} `Butterfly Mines' with a {UAV}-based thermal-imaging protocol},
  journal = {Remote Sensing},
  volume  = {10},
  number  = {11},
  pages   = {1672},
  year    = {2018},
  doi     = {10.3390/rs10111672}
}

@manual{FLIRBosonAGC2018,
  title        = {{FLIR} Camera Adjustments: Boson Application Note},
  organization = {FLIR Commercial Systems},
  address      = {Goleta, CA},
  note         = {Document No. 102-2013-100-01, Version 221},
  month        = sep,
  year         = {2018},
  url          = {https://groupgets-files.s3.amazonaws.com/boson/documents/FLIR_Camera_Adjustments_Boson_r221.pdf}
}
```
