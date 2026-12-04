# Post-hoc analysis of Example 1: an a-contrario merging test

After the sealed test, the authors changed one step of the writer's final operator to address a failure mode the writer
identified on the test ([../../results/writer/tex/80_test.tex](../../results/writer/tex/80_test.tex), "Target regions
not found"): a second focus of the same lesion is dropped, because the operator does not keep a cluster whose centroid
lies within 15 mm of a cluster already accepted, and it clears every candidate within 10 mm of an accepted cluster.
This is the row "Author intervention (post-hoc)" of Table 1 of [the paper](https://www.alphaxiv.org/abs/2612.post-learning-era). The lab, its reviewers and the writer took no
part in it.

<sub>[← back to the code of Example 1](../README.md)</sub>

## The change

[operator/](operator/) is the writer's final operator, the one tested
([../../results/writer_final/operator/](../../results/writer_final/operator/)), with one file changed:
[operator/groups.py](operator/groups.py). Its first 97 lines are the tested file; the post-hoc code is appended after
them, behind the switch `MERGE` (`True` in this copy; `False` gives the tested operator exactly).

With `MERGE = True`, `groups.regions` becomes `regions_merge`:

1. Clusters are detected as before (the most significant disc, under the global and local nulls, if its NFA < 1), but
   only the members of an accepted cluster are removed before the next search: no clearing radius (`CLEAR = 10 mm`) and
   no minimal distance between clusters (`SUP = 15 mm`).
2. The clusters are then merged two by two, best gain first, by the merging criterion of Cao, Delon, Desolneux, Musé
   and Sur (*J. Math. Imaging Vision* 27, 2007): G1 and G2 are merged when NFA(G1 ∪ G2) < NFA(G1, G2).
   - **Union:** the candidates of score ≥ s = min(s1, s2) in the smallest disc of the family (radii 1–8 mm, then
     11.3–64 mm by factors √2) that holds the members of both, under the global null (binomial tail). Its number of
     tests is n(s) × radii × thresholds.
   - **Pair:** the candidates in the disc of G1 and in that of G2 outside it, at the same threshold (trinomial tail).
     Its number of tests is the square of that of one cluster over two.
   - A merged cluster keeps the score of its more significant part; its members, calcifications and drawn disc are
     those of the union.

Everything else (time rules, two views, new bodies, scores, thresholds) is unchanged. The 15 mm distance still decides
whether a new body is answered next to a region (`operator.py`), which this analysis does not change.

## Files

| File | What it does |
|---|---|
| [run_posthoc.py](run_posthoc.py) | Runs the operator on one woman twice, as tested (`sup`) and with the merging test (`merge`), with the same inputs and outputs as the organiser's runs ([../orchestration/operator_run.py](../orchestration/operator_run.py)) |
| [run_all.sh](run_all.sh) | Runs `run_posthoc.py` on every woman of a list, a given number at a time, one thread each; it can be restarted |
| [lists.py](lists.py) | Writes the lists of the 38 training women (`train.lst`) and of the 60 test women (`test.lst`) |
| [score_posthoc.py](score_posthoc.py) | The four kinds of error of `PROBLEM.md` and the women's AUC, under two rules for a target found (below) |

## Scoring

`score_posthoc.py` counts the errors under two rules for a target found:

- **centroid**, the rule of the problem description ([../scoring/regions.py](../scoring/regions.py)), one to one;
- **set**, a target is found when any point of a flagged region lies within 2 mm of it, and a flagged region is false
  when no target lies within 2 mm of it, without the one-to-one condition.

## Results

From [../../results/posthoc/scores_test.json](../../results/posthoc/scores_test.json) and
[scores_train.json](../../results/posthoc/scores_train.json). The runs as tested reproduce the sealed-test counts of the
writer's operator exactly.

| | Target regions not found | False regions, of the flagged | Women missed | Women falsely flagged | AUC |
|---|---|---|---|---|---|
| **Test** (60 women, 64 target regions): as tested, centroid | 14 (22%) | 47 of 97 | 0 of 30 | 10 of 30 | 0.932 |
| as tested, set | 14 (22%) | 47 of 97 | 0 | 10 | 0.932 |
| merging test, centroid | 12 (19%) | 48 of 100 | 0 | 10 | 0.938 |
| merging test, set | 11 (17%) | 48 of 100 | 0 | 10 | 0.938 |
| **Training** (38 women, 39 target regions): as tested, centroid | 5 | 16 of 50 | 0 of 19 | 3 of 19 | 0.972 |
| as tested, set | 5 | 15 of 50 | 0 | 3 | 0.972 |
| merging test, centroid | 5 | 17 of 51 | 0 | 3 | 0.972 |
| merging test, set | 5 | 15 of 51 | 0 | 3 | 0.972 |

The row of Table 1 is the merging test under the set rule, on the test women.

## Reproduce

From this folder, with the prepared data of [../data_preparation/](../data_preparation/) (a root that holds
`observation/`, `validation/` and `test/`, as written by `cyprus_prepare.py`):

```bash
python3 lists.py <prepared data root> <lists folder>
```

```bash
./run_all.sh <lists folder>/test.lst <runs folder> 3
```

```bash
python3 score_posthoc.py <runs folder> <lists folder>/test.lst test
```

`run_all.sh` takes about 40 s per woman per job. The test targets are read only by the scorer. The same three
commands with `train.lst` and `train` give the training rows.

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
