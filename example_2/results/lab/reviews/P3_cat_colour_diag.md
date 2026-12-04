# P3 catalogue diagnostic (N1, frame scale, leave one session out)

S_cat computed with NO centre refinement: (a) at the rounded centre of every target box, (b) at every lab object. Non-mine objects as in the main file (not in a box +2 px, not within 0.5k of a projected site). AUC = box-centre S_cat (or best in-box unrefined object) vs unrefined non-mine objects.


## N1/F1

| held-out | AUC AT box centre | AUC AP box centre | AUC AT best in-box obj (unrefined) | AUC AP best in-box obj (unrefined) | missed boxes: centre rank<3 among non-mines | n missed |
|---|---|---|---|---|---|---|
| morning | 0.413 | 0.356 | 0.429 | 0.457 | 0 | 61 |
| noon | 0.417 | 0.444 | 0.461 | 0.487 | 3 | 52 |
| afternoon | 0.491 | 0.335 | 0.502 | 0.396 | 0 | 38 |
| pooled | 0.425 | 0.541 | 0.442 | 0.578 | 3 | 151 |

Catalogue entries matched by non-mine objects (unrefined, all held-out sessions, top 10 of 153349): afternoon:12 17.3% (mu=[-0.06, -0.04, -0.04]), noon:12 16.1% (mu=[-0.04, -0.02, -0.01]), afternoon:8 8.6% (mu=[-0.03, -0.0, 0.02]), afternoon:4 6.1% (mu=[0.25, 0.24, 0.25]), afternoon:14 5.6% (mu=[-0.05, -0.01, -0.06]), noon:13 5.1% (mu=[0.0, 0.05, 0.05]), afternoon:5 4.6% (mu=[-0.03, 0.03, 0.02]), afternoon:16 4.5% (mu=[0.06, 0.08, 0.07]), noon:15 4.1% (mu=[0.05, 0.08, 0.07]), morning:21 3.4% (mu=[0.08, 0.07, 0.13])

## N1/F2

| held-out | AUC AT box centre | AUC AP box centre | AUC AT best in-box obj (unrefined) | AUC AP best in-box obj (unrefined) | missed boxes: centre rank<3 among non-mines | n missed |
|---|---|---|---|---|---|---|
| morning | 0.376 | 0.310 | 0.399 | 0.377 | 0 | 61 |
| noon | 0.394 | 0.508 | 0.421 | 0.525 | 0 | 52 |
| afternoon | 0.399 | 0.277 | 0.415 | 0.304 | 0 | 38 |
| pooled | 0.402 | 0.567 | 0.415 | 0.581 | 0 | 151 |

Catalogue entries matched by non-mine objects (unrefined, all held-out sessions, top 10 of 153349): afternoon:12 16.3% (mu=[-0.06, -0.04, -0.04]), noon:12 11.1% (mu=[-0.04, -0.02, -0.01]), noon:13 10.3% (mu=[0.0, 0.05, 0.05]), afternoon:16 8.6% (mu=[0.06, 0.08, 0.07]), afternoon:5 5.4% (mu=[-0.03, 0.03, 0.02]), noon:9 5.3% (mu=[0.01, 0.07, 0.03]), afternoon:14 3.8% (mu=[-0.05, -0.01, -0.06]), afternoon:8 3.7% (mu=[-0.03, -0.0, 0.02]), noon:15 3.6% (mu=[0.05, 0.08, 0.07]), afternoon:1 3.3% (mu=[0.06, 0.14, 0.14])
