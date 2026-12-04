# Round-2 tests, details: run `c1`

## fewmine

Recall of the kept boxes by k (number of kept boxes per frame):

| k | frames | boxes | found | recall | AP found/total | AT found/total | FA | FA/frame |
|---|---|---|---|---|---|---|---|---|
| 1 | 65 | 65 | 51 | 0.785 | 10/18 | 41/47 | 26 | 0.40 |
| 2 | 66 | 132 | 112 | 0.848 | 21/31 | 91/101 | 21 | 0.32 |
| 3 | 63 | 189 | 166 | 0.878 | 32/44 | 134/145 | 27 | 0.43 |

Covered boxes: 1329 in 194 frames; 1 of them with the reduced enlargement (half-size + 6 px).

## minefree

Answers above threshold per frame (all are false alarms): total 107 over 217 frames, mean 0.49, max 7.

Histogram (answers: frames): 0: 152, 1: 43, 2: 13, 3: 4, 4: 2, 5: 1, 6: 1, 7: 1

- morning: 59 answers on 75 frames (29 frames with any answer)
- noon: 22 answers on 83 frames (20 frames with any answer)
- afternoon: 26 answers on 59 frames (16 frames with any answer)

| frame | session | y | x | score |
|---|---|---|---|---|
| f0002 | morning | 69 | 484 | 0.419 |
| f0006 | morning | 55 | 49 | 9.12 |
| f0009 | morning | 147 | 15 | 6.94 |
| f0009 | morning | 94 | 5 | 4.47 |
| f0010 | morning | 101 | 474 | 5.66 |
| f0014 | morning | 398 | 183 | 1.3 |
| f0018 | morning | 406 | 380 | 0.00882 |
| f0020 | morning | 379 | 453 | 1.98 |
| f0021 | morning | 182 | 358 | 2.24 |
| f0021 | morning | 373 | 173 | 1.56 |
| f0021 | morning | 307 | 415 | 0.987 |
| f0021 | morning | 257 | 452 | 0.694 |
| f0021 | morning | 478 | 408 | 0.388 |
| f0026 | morning | 112 | 45 | 4.07 |
| f0026 | morning | 199 | 118 | 0.622 |
| f0026 | morning | 354 | 41 | 0.461 |
| f0027 | morning | 469 | 85 | 1.1 |
| f0030 | morning | 269 | 131 | 4.42 |
| f0030 | morning | 105 | 391 | 0.697 |
| f0032 | morning | 43 | 276 | 7.08 |
| f0040 | morning | 158 | 395 | 1.09 |
| f0043 | morning | 27 | 485 | 12.4 |
| f0043 | morning | 37 | 437 | 0.769 |
| f0043 | morning | 510 | 268 | 0.437 |
| f0056 | morning | 235 | 357 | 2.78 |
| f0056 | morning | 362 | 400 | 0.432 |
| f0057 | morning | 199 | 129 | 3.12 |
| f0057 | morning | 30 | 387 | 2.86 |
| f0057 | morning | 277 | 374 | 2.09 |
| f0057 | morning | 139 | 405 | 0.0599 |
| f0058 | morning | 194 | 123 | 3.56 |
| f0058 | morning | 478 | 258 | 3.53 |
| f0058 | morning | 371 | 419 | 3.1 |
| f0058 | morning | 232 | 393 | 2.01 |
| f0058 | morning | 262 | 402 | 0.958 |
| f0058 | morning | 371 | 166 | 0.257 |
| f0059 | morning | 125 | 302 | 1.82 |
| f0059 | morning | 352 | 253 | 1.81 |
| f0059 | morning | 434 | 452 | 1.38 |
| f0059 | morning | 105 | 385 | 1.27 |
| f0059 | morning | 297 | 138 | 1.27 |
| f0059 | morning | 410 | 276 | 1.26 |
| f0059 | morning | 74 | 126 | 1.09 |
| f0063 | morning | 88 | 388 | 0.152 |
| f0066 | morning | 236 | 227 | 7.37 |
| f0066 | morning | 188 | 334 | 2.99 |
| f0067 | morning | 185 | 211 | 5.7 |
| f0067 | morning | 241 | 11 | 0.0138 |
| f0068 | morning | 243 | 135 | 5.71 |
| f0069 | morning | 388 | 203 | 0.624 |
| f0070 | morning | 187 | 239 | 6.26 |
| f0070 | morning | 224 | 262 | 3.93 |
| f0071 | morning | 357 | 101 | 15.8 |
| f0071 | morning | 47 | 123 | 15.8 |
| f0072 | morning | 486 | 469 | 23.4 |
| f0072 | morning | 86 | 48 | 11 |
| f0073 | morning | 497 | 4 | 0.564 |
| f0074 | morning | 299 | 462 | 15.3 |
| f0075 | morning | 225 | 444 | 5.61 |
| f0076 | noon | 182 | 354 | 0.123 |
| f0076 | noon | 197 | 247 | 0.123 |
| f0078 | noon | 467 | 206 | 0.685 |
| f0080 | noon | 120 | 293 | 0.905 |
| f0081 | noon | 276 | 181 | 1 |
| f0085 | noon | 337 | 85 | 0.329 |
| f0089 | noon | 339 | 133 | 0.745 |
| f0092 | noon | 346 | 59 | 1.98 |
| f0094 | noon | 470 | 422 | 0.0463 |
| f0095 | noon | 72 | 376 | 0.186 |
| f0096 | noon | 243 | 193 | 0.32 |
| f0097 | noon | 117 | 248 | 3.62 |
| f0107 | noon | 325 | 598 | 0.626 |
| f0108 | noon | 494 | 114 | 0.0663 |
| f0114 | noon | 371 | 94 | 0.107 |
| f0117 | noon | 209 | 392 | 0.25 |
| f0136 | noon | 57 | 156 | 0.618 |
| f0143 | noon | 303 | 422 | 2.46 |
| f0143 | noon | 376 | 153 | 0.665 |
| f0147 | noon | 130 | 258 | 1.68 |
| f0155 | noon | 236 | 40 | 0.0898 |
| f0157 | noon | 343 | 191 | 1.65 |
| f0160 | afternoon | 236 | 554 | 3.46 |
| f0160 | afternoon | 364 | 236 | 2.86 |
| f0160 | afternoon | 138 | 374 | 2.86 |
| f0160 | afternoon | 110 | 2 | 2.8 |
| f0161 | afternoon | 207 | 525 | 5.93 |
| f0161 | afternoon | 355 | 40 | 0.994 |
| f0161 | afternoon | 334 | 210 | 0.676 |
| f0162 | afternoon | 208 | 512 | 6.66 |
| f0162 | afternoon | 329 | 206 | 1.79 |
| f0168 | afternoon | 376 | 275 | 1.39 |
| f0171 | afternoon | 159 | 350 | 1.88 |
| f0172 | afternoon | 429 | 161 | 0.0885 |
| f0174 | afternoon | 269 | 162 | 1.75 |
| f0176 | afternoon | 501 | 447 | 0.388 |
| f0179 | afternoon | 255 | 329 | 2.28 |
| f0179 | afternoon | 50 | 375 | 1.42 |
| f0193 | afternoon | 48 | 638 | 2.14 |
| f0195 | afternoon | 372 | 610 | 0.358 |
| f0196 | afternoon | 354 | 501 | 0.115 |
| f0197 | afternoon | 122 | 571 | 4.11 |
| f0197 | afternoon | 32 | 546 | 1.01 |
| f0201 | afternoon | 259 | 229 | 0.714 |
| f0216 | afternoon | 280 | 425 | 5.55 |
| f0217 | afternoon | 511 | 283 | 9.79 |
| f0217 | afternoon | 405 | 565 | 1.09 |
| f0217 | afternoon | 207 | 498 | 1.06 |

