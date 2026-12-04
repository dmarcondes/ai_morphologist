# Round-2 tests, details: run `final_r3`

## fewmine

Recall of the kept boxes by k (number of kept boxes per frame):

| k | frames | boxes | found | recall | AP found/total | AT found/total | FA | FA/frame |
|---|---|---|---|---|---|---|---|---|
| 1 | 65 | 65 | 49 | 0.754 | 10/18 | 39/47 | 37 | 0.57 |
| 2 | 66 | 132 | 110 | 0.833 | 21/31 | 89/101 | 29 | 0.44 |
| 3 | 63 | 189 | 164 | 0.868 | 30/44 | 134/145 | 33 | 0.52 |

Covered boxes: 1329 in 194 frames; 1 of them with the reduced enlargement (half-size + 6 px).

## minefree

Answers above threshold per frame (all are false alarms): total 146 over 217 frames, mean 0.67, max 25.

Histogram (answers: frames): 0: 186, 1: 12, 2: 5, 3: 4, 4: 2, 5: 1, 8: 1, 9: 2, 13: 1, 15: 1, 20: 1, 25: 1

- morning: 123 answers on 75 frames (22 frames with any answer)
- noon: 2 answers on 83 frames (2 frames with any answer)
- afternoon: 21 answers on 59 frames (7 frames with any answer)

| frame | session | y | x | score |
|---|---|---|---|---|
| f0006 | morning | 55 | 49 | 8.52 |
| f0009 | morning | 148 | 15 | 11.5 |
| f0009 | morning | 94 | 5 | 5.66 |
| f0009 | morning | 397 | 428 | 0.271 |
| f0010 | morning | 98 | 475 | 19.8 |
| f0010 | morning | 104 | 473 | 16.4 |
| f0010 | morning | 99 | 468 | 5.76 |
| f0010 | morning | 263 | 373 | 4.78 |
| f0010 | morning | 90 | 471 | 0.884 |
| f0010 | morning | 55 | 415 | 0.59 |
| f0010 | morning | 107 | 467 | 0.222 |
| f0010 | morning | 207 | 538 | 0.199 |
| f0020 | morning | 379 | 453 | 6.19 |
| f0020 | morning | 483 | 178 | 4.02 |
| f0020 | morning | 304 | 363 | 2.99 |
| f0020 | morning | 359 | 187 | 2.53 |
| f0020 | morning | 220 | 394 | 0.474 |
| f0021 | morning | 182 | 358 | 10.9 |
| f0021 | morning | 478 | 408 | 10.2 |
| f0021 | morning | 373 | 173 | 9.59 |
| f0021 | morning | 241 | 183 | 8.04 |
| f0021 | morning | 305 | 415 | 6.31 |
| f0021 | morning | 257 | 452 | 6.25 |
| f0021 | morning | 57 | 203 | 5.92 |
| f0021 | morning | 441 | 469 | 4.37 |
| f0021 | morning | 429 | 388 | 2.87 |
| f0021 | morning | 167 | 355 | 0.942 |
| f0021 | morning | 468 | 212 | 0.786 |
| f0021 | morning | 480 | 371 | 0.642 |
| f0021 | morning | 449 | 381 | 0.632 |
| f0021 | morning | 139 | 348 | 0.0698 |
| f0021 | morning | 281 | 481 | 0.0346 |
| f0026 | morning | 112 | 43 | 6.23 |
| f0026 | morning | 374 | 62 | 0.814 |
| f0026 | morning | 199 | 118 | 0.389 |
| f0029 | morning | 502 | 438 | 6.31 |
| f0029 | morning | 373 | 420 | 4.73 |
| f0029 | morning | 285 | 359 | 1.67 |
| f0029 | morning | 402 | 428 | 0.583 |
| f0030 | morning | 269 | 131 | 2.05 |
| f0032 | morning | 43 | 276 | 5.76 |
| f0043 | morning | 27 | 485 | 9.86 |
| f0056 | morning | 235 | 357 | 5.8 |
| f0056 | morning | 361 | 400 | 2.07 |
| f0056 | morning | 400 | 160 | 1.2 |
| f0056 | morning | 318 | 440 | 1.02 |
| f0057 | morning | 199 | 129 | 8.33 |
| f0057 | morning | 142 | 414 | 7.09 |
| f0057 | morning | 30 | 387 | 6.86 |
| f0057 | morning | 277 | 374 | 6.25 |
| f0057 | morning | 249 | 253 | 5.21 |
| f0057 | morning | 331 | 441 | 4.46 |
| f0057 | morning | 6 | 390 | 4.4 |
| f0057 | morning | 93 | 39 | 3.2 |
| f0057 | morning | 94 | 412 | 1.59 |
| f0057 | morning | 240 | 504 | 1.53 |
| f0057 | morning | 39 | 59 | 1.38 |
| f0057 | morning | 181 | 94 | 1.35 |
| f0057 | morning | 138 | 151 | 1.23 |
| f0058 | morning | 194 | 123 | 20.9 |
| f0058 | morning | 371 | 419 | 19.6 |
| f0058 | morning | 478 | 258 | 18.6 |
| f0058 | morning | 232 | 393 | 16.4 |
| f0058 | morning | 262 | 402 | 10.4 |
| f0058 | morning | 339 | 234 | 9.66 |
| f0058 | morning | 320 | 454 | 9.48 |
| f0058 | morning | 372 | 165 | 8.63 |
| f0058 | morning | 240 | 157 | 8.62 |
| f0058 | morning | 428 | 143 | 7.82 |
| f0058 | morning | 345 | 424 | 7.01 |
| f0058 | morning | 144 | 327 | 6.6 |
| f0058 | morning | 299 | 238 | 6.43 |
| f0058 | morning | 144 | 256 | 6.08 |
| f0058 | morning | 323 | 431 | 5.01 |
| f0058 | morning | 261 | 460 | 3.02 |
| f0058 | morning | 463 | 511 | 2.64 |
| f0058 | morning | 3 | 570 | 2.3 |
| f0058 | morning | 470 | 596 | 1.87 |
| f0058 | morning | 412 | 108 | 1.72 |
| f0058 | morning | 400 | 401 | 1.37 |
| f0058 | morning | 268 | 414 | 0.857 |
| f0058 | morning | 319 | 50 | 0.669 |
| f0058 | morning | 103 | 400 | 0.468 |
| f0058 | morning | 105 | 163 | 0.347 |
| f0059 | morning | 410 | 276 | 11.7 |
| f0059 | morning | 352 | 253 | 11.7 |
| f0059 | morning | 434 | 452 | 11.6 |
| f0059 | morning | 74 | 126 | 10.7 |
| f0059 | morning | 107 | 387 | 10.6 |
| f0059 | morning | 125 | 302 | 10.6 |
| f0059 | morning | 297 | 138 | 10.1 |
| f0059 | morning | 241 | 416 | 6.96 |
| f0059 | morning | 481 | 231 | 6.35 |
| f0059 | morning | 337 | 512 | 6.32 |
| f0059 | morning | 27 | 323 | 6.12 |
| f0059 | morning | 241 | 160 | 4.3 |
| f0059 | morning | 28 | 253 | 3.72 |
| f0059 | morning | 488 | 425 | 3.1 |
| f0059 | morning | 364 | 433 | 2.85 |
| f0059 | morning | 386 | 566 | 2.34 |
| f0059 | morning | 192 | 450 | 2.04 |
| f0059 | morning | 194 | 51 | 1.02 |
| f0059 | morning | 402 | 483 | 0.683 |
| f0059 | morning | 417 | 400 | 0.678 |
| f0066 | morning | 237 | 228 | 6.15 |
| f0066 | morning | 188 | 334 | 1.99 |
| f0067 | morning | 188 | 212 | 5.14 |
| f0068 | morning | 243 | 135 | 4.94 |
| f0070 | morning | 187 | 239 | 5.73 |
| f0070 | morning | 226 | 264 | 3.39 |
| f0071 | morning | 354 | 102 | 17.6 |
| f0071 | morning | 47 | 123 | 17.6 |
| f0072 | morning | 486 | 469 | 46.2 |
| f0072 | morning | 86 | 48 | 25.3 |
| f0072 | morning | 214 | 524 | 4.17 |
| f0072 | morning | 426 | 301 | 2.1 |
| f0072 | morning | 259 | 249 | 1.67 |
| f0072 | morning | 157 | 409 | 1.57 |
| f0072 | morning | 78 | 345 | 1.32 |
| f0072 | morning | 155 | 210 | 0.518 |
| f0072 | morning | 428 | 324 | 0.423 |
| f0074 | morning | 299 | 462 | 17.8 |
| f0075 | morning | 225 | 444 | 7.83 |
| f0097 | noon | 117 | 248 | 2.44 |
| f0143 | noon | 303 | 422 | 1.86 |
| f0160 | afternoon | 364 | 236 | 14 |
| f0160 | afternoon | 236 | 554 | 12.2 |
| f0160 | afternoon | 138 | 374 | 11.1 |
| f0160 | afternoon | 110 | 2 | 9.01 |
| f0160 | afternoon | 353 | 240 | 7.25 |
| f0160 | afternoon | 127 | 378 | 5.08 |
| f0160 | afternoon | 255 | 297 | 1.07 |
| f0160 | afternoon | 2 | 352 | 0.153 |
| f0160 | afternoon | 355 | 231 | 0.0883 |
| f0161 | afternoon | 207 | 525 | 7.99 |
| f0161 | afternoon | 355 | 40 | 2.18 |
| f0161 | afternoon | 334 | 210 | 1.8 |
| f0162 | afternoon | 208 | 512 | 7.31 |
| f0162 | afternoon | 329 | 206 | 2.14 |
| f0193 | afternoon | 48 | 638 | 1.11 |
| f0197 | afternoon | 122 | 571 | 3.6 |
| f0197 | afternoon | 32 | 546 | 0.661 |
| f0216 | afternoon | 280 | 425 | 3.26 |
| f0217 | afternoon | 509 | 286 | 10.8 |
| f0217 | afternoon | 405 | 565 | 1.89 |
| f0217 | afternoon | 207 | 498 | 1.86 |

