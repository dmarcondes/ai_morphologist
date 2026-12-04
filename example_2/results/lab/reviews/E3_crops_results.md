# E3 crops: every error of organiser_runs/round_3 (final operator), tiles for the reviewer

Scripts: `reviews/E3_crops_eval.py` (evaluation, error list, joins), `reviews/E3_crops_tiles.py` (tiles, sheets), `reviews/E3_crops_report.py` (this file). Error list: `reviews/E3_crops_errors.tsv` (sections miss / false / e2). Sheets: `reviews/E3_sheets/`.

## 1. Counts (operator threshold, PROBLEM.md rule: inside box or within 2 px Euclidean, one-to-one, highest score first, ties to nearest box centre)

| | AP missed | AT missed | answers on no box | answers kept |
|---|---|---|---|---|
| this evaluation | 90 | 61 | 142 | 1754 |
| organiser summary.json | 90 | 61 | 142 | 1754 |

Totals equal summary.json: **yes**. Frames whose counts differ from errors_by_frame.csv: 0. Variants of the rule (AP, AT, false): euclid_centre [90, 61, 142]; euclid_edge [90, 61, 142]; euclid_first [90, 61, 142]; cheb_centre [90, 61, 142].
Lab answer-account rows (work/r3/tables/account_final_r3_answers.tsv): 142, joined on frame,y,x: 142, not joined: 0.

## 2. Missed boxes by session x class x half-size (sqrt(h*w)/2, px)

| session | class | <4 | 4-6 | 6-10 | >10 | all | boxes touching frame border |
|---|---|---|---|---|---|---|---|
| morning | ap_metal | 0 | 0 | 8 | 0 | 8 | 3 |
| morning | ap_plastic | 0 | 2 | 9 | 0 | 11 | 0 |
| morning | at_metal | 0 | 2 | 22 | 8 | 32 | 4 |
| morning | at_plastic | 0 | 0 | 9 | 1 | 10 | 4 |
| noon | ap_metal | 7 | 6 | 5 | 1 | 19 | 1 |
| noon | ap_plastic | 17 | 14 | 0 | 0 | 31 | 1 |
| noon | at_plastic | 0 | 1 | 1 | 0 | 2 | 2 |
| afternoon | ap_metal | 5 | 4 | 2 | 0 | 11 | 1 |
| afternoon | ap_plastic | 1 | 6 | 3 | 0 | 10 | 0 |
| afternoon | at_plastic | 3 | 11 | 2 | 1 | 17 | 3 |
| all | all | 33 | 46 | 61 | 11 | 151 | 19 |

Bins: <4 = half < 4; 4-6 = 4 <= half < 6; 6-10 = 6 <= half <= 10; >10 = half > 10.

Misses touching the frame border (box reaches row 0/511 or column 0/639): 19 of 151 (AP 6, AT 13; by session morning 11, noon 4, afternoon 4); within 2 px of the border: 20. Ids: M001 M002 M012 M014 M015 M016 M017 M030 M031 M055 M061 M064 M065 M069 M077 M121 M122 M130 M137.

Answers at missed boxes (any score, inside box + 2 px): none at all 4; at least one 147; best answer >= threshold but taken by another box 0 (). Best score among misses with a candidate: median -1.554, quartiles -3.071 / -0.585, max -0.003 (thresholds used by the operator: [0.0]).

Misses by the lab's site (work/r3/layout/layouts.pkl box_sites; pseudo-rows NO_SITE = unregistered frame, SLIP = slip box), sites with >= 3 misses:

| lab label | misses | AP | AT | ids |
|---|---|---|---|---|
| morning:10 | 28 | 0 | 28 | M009 M018 M019 M021 M022 M023 M024 M025 M027 M028 M029 M031 M034 M036 M037 M039 M040 M045 M051 M052 M053 M054 M055 M056 M057 M058 M059 M060 |
| noon:1 | 15 | 15 | 0 | M071 M073 M079 M082 M088 M091 M093 M094 M096 M101 M102 M104 M105 M106 M107 |
| afternoon:NO_SITE | 14 | 8 | 6 | M115 M116 M117 M118 M119 M120 M123 M129 M130 M135 M136 M137 M150 M151 |
| noon:15 | 14 | 14 | 0 | M062 M063 M064 M066 M067 M068 M070 M075 M076 M092 M097 M103 M108 M113 |
| morning:12 | 10 | 10 | 0 | M008 M010 M011 M020 M026 M041 M047 M048 M049 M050 |
| noon:2 | 5 | 5 | 0 | M074 M080 M083 M098 M099 |
| morning:6 | 4 | 0 | 4 | M033 M035 M042 M044 |
| morning:NO_SITE | 4 | 3 | 1 | M002 M003 M005 M006 |
| noon:0 | 4 | 4 | 0 | M072 M078 M084 M100 |
| afternoon:14 | 3 | 3 | 0 | M124 M127 M128 |
| afternoon:20 | 3 | 3 | 0 | M114 M122 M142 |
| morning:18 | 3 | 3 | 0 | M001 M013 M014 |
| morning:9 | 3 | 1 | 2 | M004 M016 M043 |
| morning:SLIP | 3 | 1 | 2 | M007 M032 M038 |
| noon:3 | 3 | 3 | 0 | M090 M095 M111 |
| noon:NO_SITE | 3 | 3 | 0 | M065 M086 M087 |

Labels with 1-2 misses: 21 labels, 32 misses. Every per-label miss count equals the lab's account_final_r3_objects.tsv n_missed (checked in E3_crops_eval.py).

## 3. Answers on no box by the lab's category and session

| lab category | morning | noon | afternoon | all |
|---|---|---|---|---|
| a_unboxed_ge5 | 16 | 1 | 21 | 38 |
| a_unboxed_lt5 | 19 | 7 | 0 | 26 |
| a_probable | 8 | 0 | 0 | 8 |
| a0_boxed_site | 0 | 0 | 0 | 0 |
| b_no_site | 19 | 21 | 26 | 66 |
| c_unregistered | 2 | 0 | 2 | 4 |
| all | 64 | 29 | 49 | 142 |

Scores: median 0.966, max 14.337; 72 below 1, 12 at or above 5. Distance to the nearest box: <= 5 px 1, 5-20 px 7, > 20 px 134, frames with no box 0. Nearest box is a missed box: 16. Within 5 px of the frame border: 7.

## 4. Persistence vs round 2 (reviews/E2_crops_errors.tsv)

Misses joined on same frame and same box; answers on no box on same frame and within 3 px.

| | round 2 errors | still errors now | gone | round 3 errors | of them persisting | new |
|---|---|---|---|---|---|---|
| AP missed | 91 | 76 | 15 | 90 | 76 | 14 |
| AT missed | 62 | 52 | 10 | 61 | 52 | 9 |
| all missed | 153 | 128 | 25 | 151 | 128 | 23 |
| answers on no box | 138 | 72 | 66 | 142 | 72 | 70 |

Round-2 errors that are gone, what is there now (round-2 ids):

- false / answer within 3px below threshold: 53 (F007 F012 F015 F016 F017 F019 F021 F023 F024 F028 F029 F032 F035 F036 F044 F046 F047 F048 F050 F052 F053 F054 F058 F061 F068 F069 F070 F071 F072 F074 F077 F078 F081 F082 F083 F088 F089 F092 F093 F101 F104 F105 F106 F107 F108 F109 F112 F115 F118 F122 F125 F133 F136)
- miss / found: 25 (M012 M013 M030 M033 M034 M035 M047 M050 M060 M065 M069 M074 M076 M077 M081 M091 M108 M109 M116 M118 M125 M143 M148 M150 M152)
- false / no answer within 3px: 13 (F001 F002 F003 F005 F039 F040 F063 F065 F075 F086 F119 F127 F128)

New errors (not in round 2):

- misses: M009 M033 M043 M045 M046 M061 M070 M071 M082 M083 M084 M087 M089 M090 M097 M113 M115 M126 M129 M131 M135 M145 M150
- answers on no box: F001 F002 F004 F005 F012 F017 F020 F021 F022 F024 F025 F028 F029 F032 F033 F034 F035 F038 F039 F041 F044 F046 F047 F050 F055 F058 F059 F061 F062 F065 F066 F067 F068 F069 F070 F072 F073 F075 F076 F077 F078 F079 F080 F081 F083 F085 F086 F088 F090 F091 F092 F093 F094 F095 F097 F100 F101 F102 F103 F105 F111 F115 F116 F117 F124 F126 F129 F130 F132 F134

By session (round 3 errors, persisting / new):

| session | misses persisting | misses new | false persisting | false new |
|---|---|---|---|---|
| morning | 55 | 6 | 35 | 29 |
| noon | 42 | 10 | 6 | 23 |
| afternoon | 31 | 7 | 31 | 18 |

## 5. Sheets (reviews/E3_sheets/)

Each tile: visible | thermal, side max(64, 4 x max(h,w)) px around the box centre (answers on no box: max(64, 4 x median box size of the frame) around the answer), nearest-neighbour to 192 px. Box outline just outside the box: green found, red missed (own box thicker). Crosses: yellow = score >= threshold, cyan = below. Top-left of each image: score of the answer nearest the tile centre. Caption: id, frame, session, round-2 id or "new"; class or "no box", half-size; best score in box+2 px (misses) / nearest box distance and edge distance (answers); lab site label / category; tile side and scale. Sort: misses session, class, half-size; answers session, score descending; controls session, class.

| sheet | n | ids |
|---|---|---|
| miss_01.png | 20 | M014 M003 M013 M006 M005 M004 M001 M061 M041 M026 M047 M008 M050 M048 M011 M010 M049 M020 M032 M045 |
| miss_02.png | 20 | M030 M040 M046 M056 M059 M031 M058 M039 M028 M025 M036 M057 M054 M021 M023 M037 M022 M060 M053 M027 |
| miss_03.png | 20 | M029 M034 M052 M024 M012 M055 M009 M007 M051 M018 M019 M044 M016 M042 M017 M038 M033 M043 M015 M035 |
| miss_04.png | 20 | M002 M081 M085 M100 M072 M086 M078 M075 M076 M103 M066 M067 M108 M097 M068 M070 M113 M062 M064 M063 |
| miss_05.png | 20 | M079 M093 M083 M084 M091 M106 M088 M074 M080 M094 M096 M073 M105 M082 M092 M095 M109 M104 M112 M090 |
| miss_06.png | 20 | M101 M102 M099 M071 M111 M107 M089 M098 M065 M110 M087 M077 M069 M115 M126 M116 M122 M142 M120 M118 |
| miss_07.png | 20 | M119 M117 M151 M114 M125 M143 M123 M145 M147 M128 M124 M149 M127 M146 M136 M137 M141 M138 M139 M132 |
| miss_08.png | 11 | M135 M140 M133 M144 M130 M131 M134 M129 M121 M148 M150 |
| fa_01.png | 20 | F059 F054 F057 F053 F030 F051 F063 F031 F056 F023 F060 F003 F052 F042 F061 F015 F018 F048 F049 F036 |
| fa_02.png | 20 | F043 F038 F019 F037 F039 F016 F020 F001 F024 F027 F017 F014 F009 F035 F062 F011 F050 F012 F010 F021 |
| fa_03.png | 20 | F006 F040 F028 F044 F041 F064 F045 F047 F029 F007 F034 F032 F025 F004 F008 F058 F046 F026 F033 F055 |
| fa_04.png | 20 | F013 F022 F002 F005 F089 F074 F087 F071 F069 F077 F082 F093 F070 F079 F067 F072 F090 F065 F075 F083 |
| fa_05.png | 20 | F066 F076 F084 F068 F080 F088 F078 F085 F081 F091 F073 F086 F092 F142 F125 F141 F120 F098 F096 F136 |
| fa_06.png | 20 | F127 F104 F115 F109 F110 F139 F112 F114 F131 F095 F134 F113 F108 F105 F138 F118 F124 F132 F128 F137 |
| fa_07.png | 20 | F094 F122 F121 F097 F106 F116 F119 F129 F130 F103 F117 F133 F107 F111 F140 F100 F126 F102 F135 F123 |
| fa_08.png | 2 | F099 F101 |
| ctrl_01.png | 20 | C01 C02 C03 C04 C05 C06 C07 C08 C09 C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20 |
| ctrl_02.png | 20 | C21 C22 C23 C24 C25 C26 C27 C28 C29 C30 C31 C32 C33 C34 C35 C36 C37 C38 C39 C40 |

Controls (found boxes, seed 20261129; allocation per session/class stratum: chosen / found boxes): morning/ap_metal 3/14, morning/ap_plastic 3/14, morning/at_metal 3/67, morning/at_plastic 4/470, noon/ap_metal 3/36, noon/ap_plastic 4/137, noon/at_metal 3/58, noon/at_plastic 4/423, afternoon/ap_metal 3/35, afternoon/ap_plastic 3/73, afternoon/at_metal 3/27, afternoon/at_plastic 4/258.

Controls: C01 f0005 b3 ap_metal; C02 f0073 b0 ap_metal; C03 f0073 b2 ap_metal; C04 f0016 b0 ap_plastic; C05 f0020 b3 ap_plastic; C06 f0071 b4 ap_plastic; C07 f0048 b11 at_metal; C08 f0053 b11 at_metal; C09 f0056 b11 at_metal; C10 f0027 b0 at_plastic; C11 f0046 b0 at_plastic; C12 f0057 b10 at_plastic; C13 f0066 b4 at_plastic; C14 f0086 b8 ap_metal; C15 f0097 b0 ap_metal; C16 f0123 b0 ap_metal; C17 f0086 b1 ap_plastic; C18 f0113 b10 ap_plastic; C19 f0116 b0 ap_plastic; C20 f0157 b2 ap_plastic; C21 f0086 b3 at_metal; C22 f0122 b7 at_metal; C23 f0148 b0 at_metal; C24 f0114 b7 at_plastic; C25 f0123 b4 at_plastic; C26 f0125 b6 at_plastic; C27 f0141 b6 at_plastic; C28 f0165 b4 ap_metal; C29 f0171 b3 ap_metal; C30 f0180 b2 ap_metal; C31 f0165 b6 ap_plastic; C32 f0200 b1 ap_plastic; C33 f0210 b1 ap_plastic; C34 f0201 b1 at_metal; C35 f0209 b0 at_metal; C36 f0211 b1 at_metal; C37 f0172 b1 at_plastic; C38 f0177 b3 at_plastic; C39 f0201 b6 at_plastic; C40 f0208 b2 at_plastic.
