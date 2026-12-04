# Round-2 tests, details: run `final_r3`

## fewmine

Recall of the kept boxes by k (number of kept boxes per frame):

| k | frames | boxes | found | recall | AP found/total | AT found/total | FA | FA/frame |
|---|---|---|---|---|---|---|---|---|
| 1 | 65 | 65 | 49 | 0.754 | 10/18 | 39/47 | 38 | 0.58 |
| 2 | 66 | 132 | 110 | 0.833 | 21/31 | 89/101 | 28 | 0.42 |
| 3 | 63 | 189 | 164 | 0.868 | 30/44 | 134/145 | 33 | 0.52 |

Covered boxes: 1329 in 194 frames; 1 of them with the reduced enlargement (half-size + 6 px).

## minefree

Answers above threshold per frame (all are false alarms): total 144 over 217 frames, mean 0.66, max 25.

Histogram (answers: frames): 0: 186, 1: 12, 2: 5, 3: 3, 4: 2, 5: 2, 6: 1, 8: 1, 9: 1, 13: 2, 21: 1, 25: 1

- morning: 122 answers on 75 frames (22 frames with any answer)
- noon: 2 answers on 83 frames (2 frames with any answer)
- afternoon: 20 answers on 59 frames (7 frames with any answer)

| frame | session | y | x | score |
|---|---|---|---|---|
| f0006 | morning | 55 | 49 | 8.51 |
| f0009 | morning | 148 | 15 | 11.5 |
| f0009 | morning | 94 | 5 | 5.66 |
| f0009 | morning | 397 | 428 | 0.266 |
| f0010 | morning | 100 | 484 | 14.5 |
| f0010 | morning | 104 | 473 | 10.8 |
| f0010 | morning | 262 | 366 | 4.93 |
| f0010 | morning | 55 | 415 | 0.744 |
| f0010 | morning | 202 | 545 | 0.352 |
| f0010 | morning | 93 | 460 | 0.31 |
| f0020 | morning | 379 | 453 | 6.52 |
| f0020 | morning | 485 | 187 | 4.16 |
| f0020 | morning | 359 | 187 | 2.88 |
| f0020 | morning | 300 | 361 | 2.34 |
| f0020 | morning | 220 | 394 | 0.267 |
| f0021 | morning | 178 | 359 | 10.9 |
| f0021 | morning | 473 | 404 | 9.95 |
| f0021 | morning | 376 | 182 | 9.65 |
| f0021 | morning | 243 | 181 | 8.11 |
| f0021 | morning | 305 | 415 | 6.28 |
| f0021 | morning | 257 | 452 | 6.16 |
| f0021 | morning | 57 | 196 | 5.98 |
| f0021 | morning | 441 | 469 | 4.38 |
| f0021 | morning | 429 | 388 | 2.91 |
| f0021 | morning | 167 | 355 | 1 |
| f0021 | morning | 468 | 212 | 0.846 |
| f0021 | morning | 453 | 384 | 0.673 |
| f0021 | morning | 480 | 371 | 0.438 |
| f0026 | morning | 112 | 43 | 6.19 |
| f0026 | morning | 375 | 64 | 1 |
| f0026 | morning | 199 | 118 | 0.436 |
| f0026 | morning | 354 | 41 | 0.117 |
| f0029 | morning | 502 | 443 | 5.11 |
| f0029 | morning | 370 | 419 | 4.87 |
| f0029 | morning | 285 | 359 | 0.938 |
| f0029 | morning | 402 | 428 | 0.714 |
| f0029 | morning | 335 | 152 | 0.122 |
| f0030 | morning | 269 | 131 | 2.04 |
| f0032 | morning | 43 | 276 | 5.75 |
| f0043 | morning | 25 | 478 | 9.86 |
| f0056 | morning | 232 | 357 | 5.87 |
| f0056 | morning | 361 | 400 | 2.11 |
| f0056 | morning | 404 | 168 | 1.41 |
| f0056 | morning | 319 | 440 | 1.06 |
| f0057 | morning | 199 | 129 | 8.34 |
| f0057 | morning | 135 | 410 | 7.05 |
| f0057 | morning | 30 | 387 | 6.94 |
| f0057 | morning | 277 | 374 | 6.33 |
| f0057 | morning | 249 | 253 | 5.33 |
| f0057 | morning | 335 | 434 | 4.52 |
| f0057 | morning | 6 | 390 | 4.48 |
| f0057 | morning | 93 | 39 | 2.2 |
| f0057 | morning | 240 | 505 | 1.63 |
| f0057 | morning | 94 | 412 | 1.56 |
| f0057 | morning | 181 | 94 | 1.36 |
| f0057 | morning | 138 | 151 | 1.06 |
| f0057 | morning | 39 | 59 | 0.357 |
| f0058 | morning | 195 | 123 | 20.9 |
| f0058 | morning | 371 | 422 | 19.6 |
| f0058 | morning | 481 | 259 | 18.7 |
| f0058 | morning | 229 | 390 | 16.4 |
| f0058 | morning | 262 | 402 | 10.4 |
| f0058 | morning | 320 | 454 | 9.51 |
| f0058 | morning | 342 | 228 | 9.51 |
| f0058 | morning | 372 | 165 | 8.66 |
| f0058 | morning | 240 | 157 | 8.65 |
| f0058 | morning | 428 | 143 | 7.74 |
| f0058 | morning | 345 | 424 | 7.05 |
| f0058 | morning | 154 | 336 | 6.64 |
| f0058 | morning | 310 | 239 | 6.28 |
| f0058 | morning | 144 | 256 | 6.12 |
| f0058 | morning | 326 | 427 | 5.04 |
| f0058 | morning | 261 | 460 | 2.86 |
| f0058 | morning | 463 | 511 | 2.69 |
| f0058 | morning | 3 | 570 | 2.35 |
| f0058 | morning | 470 | 596 | 1.92 |
| f0058 | morning | 412 | 108 | 1.65 |
| f0058 | morning | 400 | 401 | 1.36 |
| f0058 | morning | 264 | 413 | 0.908 |
| f0058 | morning | 319 | 50 | 0.72 |
| f0058 | morning | 103 | 400 | 0.511 |
| f0058 | morning | 102 | 163 | 0.395 |
| f0059 | morning | 432 | 454 | 11.8 |
| f0059 | morning | 76 | 128 | 11.1 |
| f0059 | morning | 407 | 273 | 10.8 |
| f0059 | morning | 105 | 385 | 10.8 |
| f0059 | morning | 352 | 253 | 10.8 |
| f0059 | morning | 127 | 300 | 10.7 |
| f0059 | morning | 297 | 138 | 9.29 |
| f0059 | morning | 469 | 224 | 6.43 |
| f0059 | morning | 241 | 416 | 6.23 |
| f0059 | morning | 334 | 513 | 6.1 |
| f0059 | morning | 27 | 323 | 5.63 |
| f0059 | morning | 241 | 160 | 3.54 |
| f0059 | morning | 28 | 253 | 3.23 |
| f0059 | morning | 386 | 566 | 2.29 |
| f0059 | morning | 488 | 425 | 1.98 |
| f0059 | morning | 364 | 433 | 1.98 |
| f0059 | morning | 194 | 51 | 1.36 |
| f0059 | morning | 200 | 447 | 1.34 |
| f0059 | morning | 402 | 483 | 0.854 |
| f0059 | morning | 417 | 400 | 0.557 |
| f0059 | morning | 452 | 431 | 0.167 |
| f0066 | morning | 237 | 228 | 6.15 |
| f0066 | morning | 188 | 334 | 1.99 |
| f0067 | morning | 188 | 212 | 5.14 |
| f0068 | morning | 243 | 135 | 4.94 |
| f0070 | morning | 187 | 239 | 5.72 |
| f0070 | morning | 226 | 264 | 3.39 |
| f0071 | morning | 354 | 102 | 17.6 |
| f0071 | morning | 47 | 123 | 17.6 |
| f0072 | morning | 480 | 472 | 46.3 |
| f0072 | morning | 79 | 42 | 25.4 |
| f0072 | morning | 211 | 524 | 4.09 |
| f0072 | morning | 426 | 301 | 2.25 |
| f0072 | morning | 157 | 409 | 1.43 |
| f0072 | morning | 259 | 249 | 1.28 |
| f0072 | morning | 78 | 345 | 1.13 |
| f0072 | morning | 428 | 324 | 0.575 |
| f0072 | morning | 154 | 223 | 0.136 |
| f0074 | morning | 295 | 467 | 17.8 |
| f0075 | morning | 232 | 434 | 7.83 |
| f0097 | noon | 117 | 248 | 2.43 |
| f0143 | noon | 303 | 422 | 1.85 |
| f0160 | afternoon | 237 | 559 | 12.3 |
| f0160 | afternoon | 364 | 236 | 11.1 |
| f0160 | afternoon | 138 | 374 | 11.1 |
| f0160 | afternoon | 105 | 3 | 9.06 |
| f0160 | afternoon | 353 | 240 | 5.12 |
| f0160 | afternoon | 127 | 378 | 5.12 |
| f0160 | afternoon | 255 | 297 | 1.12 |
| f0160 | afternoon | 2 | 352 | 0.197 |
| f0161 | afternoon | 206 | 547 | 7.98 |
| f0161 | afternoon | 355 | 40 | 2.18 |
| f0161 | afternoon | 334 | 210 | 1.79 |
| f0162 | afternoon | 201 | 499 | 7.31 |
| f0162 | afternoon | 329 | 206 | 2.14 |
| f0193 | afternoon | 35 | 639 | 1.11 |
| f0197 | afternoon | 119 | 567 | 3.59 |
| f0197 | afternoon | 32 | 546 | 0.655 |
| f0216 | afternoon | 280 | 425 | 3.26 |
| f0217 | afternoon | 509 | 286 | 10.8 |
| f0217 | afternoon | 407 | 570 | 1.88 |
| f0217 | afternoon | 209 | 503 | 1.85 |

