### ablations

| variant | errors | AP missed | AT missed | false alarms | morning | noon | afternoon |
|---|---|---|---|---|---|---|---|
| **final operator** | 322 | 149 | 128 | 45 | 138 | 98 | 86 |
| without the thermal statistic | 484 | 106 | 217 | 161 | 283 | 103 | 98 |
| without the spatial context | 334 | 154 | 135 | 45 | 142 | 103 | 89 |
| visible statistic alone | 483 | 113 | 227 | 143 | 284 | 110 | 89 |
| first-order votes only (no line vote) | 424 | 187 | 164 | 73 | 159 | 144 | 121 |
| context by refitting the whole mixture (earlier form) | 316 | 147 | 122 | 47 | 135 | 98 | 83 |
| same, without thermal | 842 | 102 | 214 | 526 | 282 | 106 | 454 |

### sensitivity to the conventions of §4.8

| variant | errors | AP missed | AT missed | false alarms | morning | noon | afternoon |
|---|---|---|---|---|---|---|---|
| k₀ = 15 | 355 | 163 | 156 | 36 | 155 | 110 | 90 |
| k₀ = 40 | 318 | 140 | 123 | 55 | 141 | 98 | 79 |
| last rank ≤ 100 | 320 | 147 | 128 | 45 | 138 | 98 | 84 |
| last rank ≤ 250 | 322 | 149 | 128 | 45 | 138 | 98 | 86 |
| tail fraction 0.2 | 321 | 150 | 128 | 43 | 137 | 99 | 85 |
| tail fraction 0.45 | 316 | 148 | 123 | 45 | 137 | 97 | 82 |
| EM start a = 0.2 | 322 | 150 | 127 | 45 | 138 | 99 | 85 |
| EM start a = 0.45 | 321 | 148 | 128 | 45 | 138 | 97 | 86 |
| EM start π = 0.01 | 318 | 149 | 124 | 45 | 138 | 98 | 82 |
| EM start π = 0.08 | 328 | 149 | 134 | 45 | 138 | 99 | 91 |
| 0.5 pseudo-mines | 322 | 150 | 127 | 45 | 139 | 97 | 86 |
| 6 pseudo-mines | 323 | 149 | 128 | 46 | 138 | 99 | 86 |
| link level −4 | 322 | 149 | 128 | 45 | 138 | 98 | 86 |
| link level 0 | 323 | 149 | 128 | 46 | 138 | 98 | 87 |
| context set L ≥ −1 | 322 | 150 | 126 | 46 | 138 | 98 | 86 |
| context set L ≥ 2 | 323 | 150 | 128 | 45 | 138 | 98 | 87 |
| ring half-width 0.5 px | 327 | 154 | 132 | 41 | 140 | 102 | 85 |
| ring half-width 1.25 px | 315 | 149 | 115 | 51 | 140 | 91 | 84 |
| derivative scale 0.7 px (both orders) | 324 | 158 | 122 | 44 | 135 | 105 | 84 |
| derivative scale 1.4 px (both orders) | 367 | 152 | 142 | 73 | 148 | 116 | 103 |
| three scales 0.7, 1, 1.4 px summed | 309 | 141 | 117 | 51 | 136 | 95 | 78 |
| thermal derivative scale 1 px | 319 | 148 | 124 | 47 | 137 | 101 | 81 |
| thermal derivative scale 3 px | 323 | 150 | 127 | 46 | 143 | 97 | 83 |
| weight cap 3 | 351 | 170 | 149 | 32 | 142 | 98 | 111 |
| weight cap 8 | 303 | 124 | 110 | 69 | 139 | 91 | 73 |
| quantiles of ℓ: 0.95, 0.995 | 319 | 148 | 128 | 43 | 135 | 98 | 86 |
| 250 peaks per band | 327 | 151 | 134 | 42 | 142 | 102 | 83 |
| threshold L ≥ −1 (diagnostic) | 312 | 130 | 96 | 86 | 142 | 91 | 79 |
| threshold L ≥ +1 (diagnostic) | 360 | 167 | 166 | 27 | 158 | 104 | 98 |

### stress tests

| input transform | errors | AP missed | AT missed | false alarms | morning | noon | afternoon |
|---|---|---|---|---|---|---|---|
| none (final operator) | 322 | 149 | 128 | 45 | 138 | 98 | 86 |
| thermal shown in grey, white = hot | 321 | 148 | 128 | 45 | 138 | 98 | 85 |
| thermal shown in grey, black = hot | 321 | 148 | 128 | 45 | 138 | 98 | 85 |
| thermal replaced by white noise | 470 | 148 | 291 | 31 | 290 | 90 | 90 |
| visible: channels permuted, mean shifted to green, contrast ×0.9 | 353 | 165 | 127 | 61 | 154 | 108 | 91 |
| visible: contrast halved | 323 | 150 | 128 | 45 | 141 | 97 | 85 |
| visible: gamma 0.6 | 334 | 158 | 117 | 59 | 130 | 108 | 96 |
| visible: Gaussian blur σ = 1 px | 369 | 164 | 145 | 60 | 146 | 122 | 101 |
| visible: JPEG quality 40 | 426 | 188 | 194 | 44 | 163 | 142 | 121 |
| visible: logarithm, log(1 + I/16) | 348 | 174 | 119 | 55 | 121 | 116 | 111 |

### built and not adopted (final pipeline)

| variant | errors | AP missed | AT missed | false alarms | morning | noon | afternoon |
|---|---|---|---|---|---|---|---|
| thermal re-registration (≤ 10 px) | 320 | 149 | 120 | 51 | 135 | 98 | 87 |
| square rims, 4 orientations | 361 | 162 | 156 | 43 | 151 | 113 | 97 |
