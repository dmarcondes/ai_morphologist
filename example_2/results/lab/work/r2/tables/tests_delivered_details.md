# Round-2 tests, details: run `delivered`

## fewmine

Recall of the kept boxes by k (number of kept boxes per frame):

| k | frames | boxes | found | recall | AP found/total | AT found/total | FA | FA/frame |
|---|---|---|---|---|---|---|---|---|
| 1 | 65 | 65 | 50 | 0.769 | 10/18 | 40/47 | 20 | 0.31 |
| 2 | 66 | 132 | 110 | 0.833 | 20/31 | 90/101 | 20 | 0.30 |
| 3 | 63 | 189 | 162 | 0.857 | 30/44 | 132/145 | 23 | 0.37 |

Covered boxes: 1329 in 194 frames; 1 of them with the reduced enlargement (half-size + 6 px).

## minefree

Answers above threshold per frame (all are false alarms): total 81 over 217 frames, mean 0.37, max 6.

Histogram (answers: frames): 0: 180, 1: 15, 2: 10, 3: 6, 4: 3, 5: 2, 6: 1

- morning: 52 answers on 75 frames (26 frames with any answer)
- noon: 9 answers on 83 frames (3 frames with any answer)
- afternoon: 20 answers on 59 frames (8 frames with any answer)

| frame | session | y | x | score |
|---|---|---|---|---|
| f0006 | morning | 55 | 49 | 9.78 |
| f0009 | morning | 147 | 14 | 5.3 |
| f0010 | morning | 101 | 474 | 5.87 |
| f0010 | morning | 262 | 371 | 0.835 |
| f0011 | morning | 67 | 417 | 0.216 |
| f0012 | morning | 103 | 413 | 2.34 |
| f0012 | morning | 484 | 206 | 0.466 |
| f0012 | morning | 434 | 476 | 0.21 |
| f0012 | morning | 178 | 293 | 0.139 |
| f0020 | morning | 304 | 363 | 0.245 |
| f0021 | morning | 182 | 358 | 0.83 |
| f0021 | morning | 373 | 173 | 0.268 |
| f0023 | morning | 386 | 180 | 0.0537 |
| f0026 | morning | 112 | 43 | 2.95 |
| f0029 | morning | 373 | 420 | 4.26 |
| f0029 | morning | 502 | 438 | 1.52 |
| f0030 | morning | 269 | 131 | 3.91 |
| f0030 | morning | 105 | 391 | 0.0592 |
| f0032 | morning | 43 | 276 | 5.44 |
| f0040 | morning | 154 | 389 | 1.96 |
| f0043 | morning | 27 | 485 | 16.1 |
| f0043 | morning | 37 | 437 | 2.32 |
| f0043 | morning | 500 | 265 | 1.59 |
| f0043 | morning | 5 | 436 | 0.431 |
| f0056 | morning | 235 | 357 | 4.18 |
| f0056 | morning | 400 | 160 | 0.771 |
| f0056 | morning | 361 | 400 | 0.41 |
| f0057 | morning | 199 | 129 | 4.01 |
| f0057 | morning | 277 | 374 | 2.72 |
| f0057 | morning | 30 | 387 | 0.517 |
| f0058 | morning | 478 | 258 | 3.82 |
| f0058 | morning | 232 | 393 | 2.14 |
| f0058 | morning | 194 | 123 | 2.05 |
| f0058 | morning | 371 | 419 | 1.71 |
| f0059 | morning | 407 | 273 | 2.16 |
| f0059 | morning | 352 | 253 | 2.06 |
| f0059 | morning | 125 | 302 | 1.9 |
| f0059 | morning | 105 | 385 | 1.47 |
| f0059 | morning | 434 | 452 | 0.121 |
| f0066 | morning | 238 | 228 | 6.83 |
| f0066 | morning | 187 | 332 | 2.79 |
| f0067 | morning | 185 | 211 | 7.6 |
| f0068 | morning | 243 | 135 | 5.06 |
| f0070 | morning | 187 | 239 | 6.41 |
| f0070 | morning | 224 | 262 | 4.41 |
| f0071 | morning | 357 | 101 | 15 |
| f0071 | morning | 50 | 122 | 15 |
| f0071 | morning | 255 | 550 | 0.756 |
| f0072 | morning | 486 | 469 | 20.8 |
| f0072 | morning | 84 | 46 | 9.26 |
| f0074 | morning | 299 | 462 | 15.8 |
| f0075 | morning | 225 | 444 | 4.07 |
| f0085 | noon | 199 | 291 | 0.996 |
| f0085 | noon | 380 | 262 | 0.276 |
| f0085 | noon | 174 | 530 | 0.171 |
| f0103 | noon | 114 | 355 | 1.79 |
| f0103 | noon | 312 | 315 | 0.854 |
| f0103 | noon | 416 | 472 | 0.815 |
| f0103 | noon | 490 | 342 | 0.671 |
| f0103 | noon | 386 | 289 | 0.198 |
| f0157 | noon | 343 | 191 | 1.85 |
| f0160 | afternoon | 364 | 236 | 4.75 |
| f0160 | afternoon | 138 | 374 | 4.73 |
| f0160 | afternoon | 236 | 554 | 4.1 |
| f0160 | afternoon | 110 | 2 | 2.96 |
| f0160 | afternoon | 353 | 240 | 1.9 |
| f0160 | afternoon | 127 | 378 | 1.9 |
| f0161 | afternoon | 207 | 525 | 5.8 |
| f0161 | afternoon | 355 | 40 | 1.3 |
| f0161 | afternoon | 334 | 210 | 1.04 |
| f0162 | afternoon | 208 | 512 | 6.93 |
| f0162 | afternoon | 329 | 206 | 2.34 |
| f0193 | afternoon | 48 | 638 | 2.4 |
| f0197 | afternoon | 122 | 571 | 5.14 |
| f0197 | afternoon | 46 | 545 | 1.85 |
| f0213 | afternoon | 15 | 585 | 1.89 |
| f0213 | afternoon | 327 | 367 | 1.75 |
| f0216 | afternoon | 280 | 425 | 5.59 |
| f0217 | afternoon | 509 | 286 | 8.41 |
| f0217 | afternoon | 207 | 498 | 1.69 |
| f0217 | afternoon | 405 | 565 | 1.62 |

