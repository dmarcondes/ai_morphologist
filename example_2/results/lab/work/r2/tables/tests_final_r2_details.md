# Round-2 tests, details: run `final_r2`

## fewmine

Recall of the kept boxes by k (number of kept boxes per frame):

| k | frames | boxes | found | recall | AP found/total | AT found/total | FA | FA/frame |
|---|---|---|---|---|---|---|---|---|
| 1 | 65 | 65 | 51 | 0.785 | 10/18 | 41/47 | 34 | 0.52 |
| 2 | 66 | 132 | 115 | 0.871 | 22/31 | 93/101 | 30 | 0.45 |
| 3 | 63 | 189 | 169 | 0.894 | 33/44 | 136/145 | 38 | 0.60 |

Covered boxes: 1329 in 194 frames; 1 of them with the reduced enlargement (half-size + 6 px).

## minefree

Answers above threshold per frame (all are false alarms): total 149 over 217 frames, mean 0.69, max 9.

Histogram (answers: frames): 0: 138, 1: 43, 2: 22, 3: 9, 5: 1, 6: 2, 9: 2

- morning: 79 answers on 75 frames (34 frames with any answer)
- noon: 33 answers on 83 frames (26 frames with any answer)
- afternoon: 37 answers on 59 frames (19 frames with any answer)

| frame | session | y | x | score |
|---|---|---|---|---|
| f0002 | morning | 69 | 484 | 1.02 |
| f0002 | morning | 77 | 65 | 0.446 |
| f0002 | morning | 216 | 83 | 0.446 |
| f0006 | morning | 55 | 49 | 9.17 |
| f0009 | morning | 147 | 15 | 7.08 |
| f0009 | morning | 94 | 5 | 4.79 |
| f0010 | morning | 101 | 474 | 5.96 |
| f0010 | morning | 263 | 373 | 0.277 |
| f0014 | morning | 406 | 188 | 1.59 |
| f0017 | morning | 463 | 91 | 0.297 |
| f0018 | morning | 406 | 380 | 0.54 |
| f0020 | morning | 379 | 453 | 2.5 |
| f0020 | morning | 304 | 363 | 1 |
| f0020 | morning | 483 | 178 | 0.0418 |
| f0021 | morning | 373 | 173 | 3.96 |
| f0021 | morning | 305 | 415 | 2.86 |
| f0021 | morning | 241 | 183 | 2.59 |
| f0021 | morning | 257 | 452 | 2.03 |
| f0021 | morning | 182 | 358 | 1.65 |
| f0023 | morning | 378 | 177 | 0.323 |
| f0026 | morning | 112 | 43 | 4.39 |
| f0026 | morning | 199 | 118 | 1.39 |
| f0026 | morning | 354 | 41 | 1.25 |
| f0027 | morning | 469 | 85 | 1.51 |
| f0029 | morning | 373 | 420 | 0.703 |
| f0029 | morning | 502 | 438 | 0.261 |
| f0030 | morning | 269 | 131 | 4.63 |
| f0030 | morning | 105 | 391 | 1.29 |
| f0032 | morning | 43 | 276 | 7.31 |
| f0032 | morning | 172 | 132 | 0.114 |
| f0033 | morning | 445 | 198 | 0.276 |
| f0040 | morning | 154 | 389 | 1.58 |
| f0043 | morning | 27 | 485 | 12.4 |
| f0043 | morning | 37 | 437 | 1.19 |
| f0043 | morning | 510 | 268 | 0.957 |
| f0056 | morning | 235 | 357 | 3.17 |
| f0056 | morning | 361 | 400 | 1.01 |
| f0056 | morning | 319 | 440 | 0.000514 |
| f0057 | morning | 199 | 129 | 4.5 |
| f0057 | morning | 277 | 374 | 4.21 |
| f0057 | morning | 30 | 387 | 3.38 |
| f0057 | morning | 93 | 39 | 1.66 |
| f0057 | morning | 139 | 405 | 1.21 |
| f0057 | morning | 246 | 244 | 0.276 |
| f0058 | morning | 194 | 123 | 6.15 |
| f0058 | morning | 371 | 419 | 5.74 |
| f0058 | morning | 372 | 165 | 3.04 |
| f0058 | morning | 320 | 454 | 2.48 |
| f0058 | morning | 428 | 143 | 2.32 |
| f0058 | morning | 240 | 157 | 2.21 |
| f0058 | morning | 478 | 258 | 1.74 |
| f0058 | morning | 299 | 238 | 0.902 |
| f0058 | morning | 232 | 393 | 0.409 |
| f0059 | morning | 125 | 302 | 3.15 |
| f0059 | morning | 434 | 452 | 2.91 |
| f0059 | morning | 105 | 385 | 2.69 |
| f0059 | morning | 352 | 253 | 1.94 |
| f0059 | morning | 297 | 138 | 1.29 |
| f0059 | morning | 337 | 512 | 0.976 |
| f0059 | morning | 74 | 126 | 0.876 |
| f0059 | morning | 27 | 323 | 0.638 |
| f0059 | morning | 29 | 252 | 0.147 |
| f0060 | morning | 80 | 542 | 0.163 |
| f0063 | morning | 88 | 388 | 0.598 |
| f0066 | morning | 238 | 228 | 7.56 |
| f0066 | morning | 188 | 334 | 3.33 |
| f0067 | morning | 188 | 212 | 5.89 |
| f0067 | morning | 243 | 12 | 0.573 |
| f0068 | morning | 243 | 135 | 5.94 |
| f0069 | morning | 389 | 206 | 1.13 |
| f0070 | morning | 187 | 239 | 6.48 |
| f0070 | morning | 226 | 264 | 4.25 |
| f0071 | morning | 354 | 102 | 15.6 |
| f0071 | morning | 47 | 123 | 15.6 |
| f0072 | morning | 486 | 469 | 22.2 |
| f0072 | morning | 86 | 48 | 10.9 |
| f0073 | morning | 497 | 4 | 1.07 |
| f0074 | morning | 299 | 462 | 14.8 |
| f0075 | morning | 225 | 444 | 5.7 |
| f0076 | noon | 182 | 354 | 0.597 |
| f0076 | noon | 197 | 247 | 0.597 |
| f0078 | noon | 467 | 206 | 1.15 |
| f0080 | noon | 122 | 291 | 1.48 |
| f0080 | noon | 443 | 85 | 0.386 |
| f0081 | noon | 274 | 183 | 1.48 |
| f0085 | noon | 337 | 85 | 0.732 |
| f0089 | noon | 339 | 133 | 1.28 |
| f0089 | noon | 276 | 159 | 0.323 |
| f0089 | noon | 307 | 48 | 0.323 |
| f0092 | noon | 346 | 59 | 2.51 |
| f0094 | noon | 470 | 422 | 0.622 |
| f0094 | noon | 162 | 139 | 0.0821 |
| f0095 | noon | 72 | 376 | 0.633 |
| f0096 | noon | 243 | 193 | 0.967 |
| f0097 | noon | 117 | 248 | 4.03 |
| f0098 | noon | 186 | 317 | 0.146 |
| f0105 | noon | 464 | 505 | 0.45 |
| f0107 | noon | 325 | 598 | 1.18 |
| f0108 | noon | 494 | 114 | 0.652 |
| f0109 | noon | 34 | 525 | 0.0574 |
| f0114 | noon | 371 | 94 | 0.817 |
| f0114 | noon | 490 | 342 | 0.111 |
| f0117 | noon | 209 | 392 | 0.774 |
| f0120 | noon | 384 | 262 | 0.639 |
| f0136 | noon | 57 | 156 | 1.35 |
| f0141 | noon | 67 | 61 | 0.165 |
| f0142 | noon | 481 | 237 | 0.568 |
| f0143 | noon | 303 | 422 | 2.9 |
| f0143 | noon | 376 | 153 | 1.42 |
| f0147 | noon | 130 | 258 | 2.11 |
| f0155 | noon | 236 | 40 | 0.664 |
| f0157 | noon | 340 | 183 | 2.07 |
| f0160 | afternoon | 236 | 554 | 3.84 |
| f0160 | afternoon | 364 | 236 | 3.29 |
| f0160 | afternoon | 138 | 374 | 3.29 |
| f0160 | afternoon | 110 | 2 | 3.12 |
| f0160 | afternoon | 353 | 240 | 0.447 |
| f0160 | afternoon | 127 | 378 | 0.447 |
| f0161 | afternoon | 207 | 525 | 6.21 |
| f0161 | afternoon | 355 | 40 | 1.6 |
| f0161 | afternoon | 334 | 210 | 1.3 |
| f0162 | afternoon | 208 | 512 | 6.86 |
| f0162 | afternoon | 329 | 206 | 2.31 |
| f0168 | afternoon | 373 | 276 | 1.94 |
| f0171 | afternoon | 159 | 350 | 2.31 |
| f0171 | afternoon | 451 | 339 | 0.389 |
| f0172 | afternoon | 429 | 161 | 0.585 |
| f0174 | afternoon | 269 | 162 | 2.18 |
| f0174 | afternoon | 361 | 434 | 0.0973 |
| f0176 | afternoon | 501 | 447 | 0.881 |
| f0179 | afternoon | 255 | 329 | 2.79 |
| f0179 | afternoon | 50 | 375 | 1.97 |
| f0179 | afternoon | 329 | 547 | 0.368 |
| f0183 | afternoon | 7 | 372 | 0.0602 |
| f0193 | afternoon | 48 | 638 | 2.39 |
| f0195 | afternoon | 372 | 610 | 1.02 |
| f0196 | afternoon | 354 | 501 | 0.768 |
| f0196 | afternoon | 299 | 620 | 0.184 |
| f0197 | afternoon | 122 | 571 | 4.52 |
| f0197 | afternoon | 32 | 546 | 1.54 |
| f0201 | afternoon | 259 | 229 | 1.39 |
| f0201 | afternoon | 334 | 360 | 0.438 |
| f0207 | afternoon | 167 | 492 | 0.342 |
| f0213 | afternoon | 327 | 367 | 0.773 |
| f0213 | afternoon | 15 | 585 | 0.346 |
| f0216 | afternoon | 280 | 425 | 5.74 |
| f0217 | afternoon | 509 | 286 | 9.89 |
| f0217 | afternoon | 405 | 565 | 1.48 |
| f0217 | afternoon | 207 | 498 | 1.45 |

