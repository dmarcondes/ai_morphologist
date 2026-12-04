# Error catalogue (visual), 217 development frames

Source: `work/tables/errors_final.tsv` (285 misses, 43 false alarms); sheets `work/fig/errors/miss_00..11.png`, `fa_00..01.png`; ambiguous tiles re-cropped at 6x in `work/fig/errors/zoom/`. Categories assigned by eye. "(zoomed)" = checked on a 6x crop; "(uncertain)" = borderline call.

Note: `miss_12.png`-`miss_14.png` and `fa_02.png` are stale (older timestamp, ids M288+ not in the current table) and were not used.

## 1. Summary counts

### Misses (n=285)

| group | n | M-clear | M-lowcontrast | M-tiny | M-occluded | M-border | M-invisible | M-other |
|---|---|---|---|---|---|---|---|---|
| All | 285 | 134 | 46 | 80 | 0 | 23 | 2 | 0 |
| morning | 116 | 75 | 27 | 1 | 0 | 12 | 1 | 0 |
| noon | 94 | 33 | 5 | 49 | 0 | 6 | 1 | 0 |
| afternoon | 75 | 26 | 14 | 30 | 0 | 5 | 0 | 0 |
| AP | 151 | 52 | 23 | 68 | 0 | 7 | 1 | 0 |
| AT | 134 | 82 | 23 | 12 | 0 | 16 | 1 | 0 |
| ap_plastic | 95 | 30 | 14 | 49 | 0 | 1 | 1 | 0 |
| ap_metal | 56 | 22 | 9 | 19 | 0 | 6 | 0 | 0 |
| at_plastic | 77 | 37 | 16 | 12 | 0 | 12 | 0 | 0 |
| at_metal | 57 | 45 | 7 | 0 | 0 | 4 | 1 | 0 |

### False alarms (n=43)

| F-mine | F-minepart | F-stone | F-vegetation | F-hole | F-soil | F-thermal | F-border | F-other |
|---|---|---|---|---|---|---|---|---|
| 14 | 0 | 5 | 4 | 6 | 2 | 8 | 2 | 2 |

F by time of day: morning: F-border 1, F-hole 2, F-mine 9, F-other 2, F-thermal 6, F-vegetation 3; noon: F-mine 1, F-soil 1, F-stone 4, F-vegetation 1; afternoon: F-border 1, F-hole 4, F-mine 4, F-soil 1, F-stone 1, F-thermal 2

## 2. Full list

### Misses

| id | frame | time | class | r | category | remark |
|---|---|---|---|---|---|---|
| M000 | f0001 | morning | ap_metal | 9.2 | M-border | small greenish disc cut by bottom border; thermal faint warm |
| M001 | f0002 | morning | at_plastic | 15.2 | M-border | large disc cut by left border; thermal hot crescent |
| M002 | f0003 | morning | at_plastic | 13.4 | M-border | large disc cut by left border; thermal hot crescent |
| M003 | f0005 | morning | ap_metal | 6.7 | M-lowcontrast | faint small grey disc in grass; thermal nothing |
| M004 | f0008 | morning | ap_metal | 9.0 | M-clear | small dark-rimmed disc, pale centre; thermal hot blob |
| M005 | f0009 | morning | ap_metal | 8.2 | M-lowcontrast | pale elongated rectangle, grass tone (zoomed); white dot beside; thermal flat |
| M006 | f0009 | morning | ap_metal | 7.5 | M-clear | small dark-rimmed disc; thermal hot blob |
| M007 | f0014 | morning | at_metal | 12.4 | M-invisible | no object seen in grass; thermal small hot dot |
| M008 | f0016 | morning | ap_plastic | 7.7 | M-lowcontrast | dark disc inside dark shadow strip; thermal cold disc |
| M009 | f0016 | morning | ap_metal | 6.0 | M-lowcontrast | faint pale-yellow blob, grass-like tone (zoomed); thermal strong hot blob |
| M010 | f0017 | morning | ap_plastic | 6.7 | M-lowcontrast | dark object in shadow strip; thermal faint cold spot |
| M011 | f0018 | morning | at_metal | 11.2 | M-clear | grey metallic disc with highlight; thermal ring |
| M012 | f0018 | morning | ap_plastic | 7.9 | M-lowcontrast | dark square-ish object in shadow; thermal cold spot |
| M013 | f0019 | morning | ap_plastic | 7.3 | M-lowcontrast | dark object in shadow strip; thermal faint cold |
| M014 | f0020 | morning | ap_plastic | 8.0 | M-lowcontrast | dark disc in shadow strip; thermal cold disc |
| M015 | f0021 | morning | at_metal | 12.2 | M-clear | grey metallic disc; thermal ring |
| M016 | f0021 | morning | at_metal | 11.0 | M-border | disc cut by top border; thermal ring |
| M017 | f0022 | morning | ap_metal | 8.0 | M-clear | small ring with pale centre; thermal nothing |
| M018 | f0023 | morning | at_metal | 12.5 | M-clear | grey metallic disc with highlight; thermal ring |
| M019 | f0024 | morning | ap_metal | 7.2 | M-border | small ring at top border; thermal nothing |
| M020 | f0025 | morning | ap_metal | 6.7 | M-border | small ring near top border; thermal nothing |
| M021 | f0026 | morning | at_plastic | 8.7 | M-border | dark ringed disc cut by left border; thermal faint ring |
| M022 | f0026 | morning | at_metal | 12.0 | M-clear | grey metallic disc; thermal ring |
| M023 | f0026 | morning | at_plastic | 6.9 | M-border | at corner, no object resolvable; thermal nothing |
| M024 | f0030 | morning | ap_plastic | 8.2 | M-clear | dark square in shadow patch, distinct; thermal nothing clear |
| M025 | f0030 | morning | at_plastic | 7.2 | M-border | bright blue object cut by bottom border; thermal nothing |
| M026 | f0030 | morning | at_metal | 13.2 | M-clear | grey metallic disc with highlight; thermal ring |
| M027 | f0031 | morning | at_metal | 13.2 | M-clear | grey metallic disc with highlight; thermal nothing |
| M028 | f0031 | morning | ap_plastic | 7.9 | M-lowcontrast | dark square-ish object in shadow; thermal faint warm dot |
| M029 | f0032 | morning | at_metal | 12.5 | M-clear | grey metallic disc; thermal ring |
| M030 | f0033 | morning | at_plastic | 10.5 | M-clear | concentric-ring disc, dark centre; thermal hot blob offset |
| M031 | f0034 | morning | at_metal | 8.7 | M-clear | grey disc, moderate contrast; thermal weak ring |
| M032 | f0034 | morning | at_plastic | 9.2 | M-clear | concentric-ring disc; thermal hot blob |
| M033 | f0035 | morning | at_metal | 9.0 | M-clear | grey disc with highlight; thermal nothing |
| M034 | f0036 | morning | at_metal | 8.7 | M-clear | grey disc with highlight; thermal faint ring |
| M035 | f0037 | morning | at_metal | 10.5 | M-clear | grey disc with highlight; thermal nothing |
| M036 | f0037 | morning | at_plastic | 10.7 | M-clear | concentric-ring disc; thermal hot crescent |
| M037 | f0038 | morning | at_metal | 8.0 | M-clear | grey disc with highlight; thermal nothing |
| M038 | f0038 | morning | ap_plastic | 5.5 | M-lowcontrast | small dark object in shadow patch; thermal nothing |
| M039 | f0038 | morning | at_plastic | 9.7 | M-clear | dark concentric-ring disc; thermal hot crescent |
| M040 | f0039 | morning | at_plastic | 11.0 | M-clear | concentric-ring disc in shadow; thermal hot blob |
| M041 | f0040 | morning | at_metal | 9.2 | M-clear | grey disc with highlight; thermal nothing |
| M042 | f0040 | morning | at_plastic | 10.2 | M-clear | concentric-ring disc; thermal hot blob |
| M043 | f0041 | morning | at_metal | 8.0 | M-clear | grey disc with highlight; thermal nothing |
| M044 | f0041 | morning | at_plastic | 11.0 | M-clear | concentric-ring disc; thermal hot crescent |
| M045 | f0042 | morning | at_plastic | 11.7 | M-clear | concentric-ring disc, slightly faint; thermal hot blob |
| M046 | f0042 | morning | at_metal | 9.2 | M-clear | grey disc with highlight; thermal nothing |
| M047 | f0042 | morning | at_metal | 5.5 | M-border | pale object cut by top border; thermal nothing |
| M048 | f0043 | morning | at_metal | 9.4 | M-clear | yellowish ringed disc; thermal hot blob just above |
| M049 | f0043 | morning | at_plastic | 9.4 | M-clear | concentric-ring disc near bottom edge; thermal hot blob |
| M050 | f0044 | morning | at_metal | 7.5 | M-border | pale disc next to bottom border; thermal nothing |
| M051 | f0044 | morning | ap_plastic | 9.0 | M-lowcontrast | grey oval, shadow-like tone, borderline clear (zoomed); thermal cluttered |
| M052 | f0044 | morning | at_plastic | 8.7 | M-clear | concentric-ring disc; thermal hot blob |
| M053 | f0044 | morning | at_plastic | 8.2 | M-clear | dark ringed disc; thermal hot blob |
| M054 | f0045 | morning | at_plastic | 9.4 | M-clear | bright whitish disc; thermal ring; log-odds +8.8 yet missed |
| M055 | f0045 | morning | at_metal | 9.2 | M-clear | small pale disc; thermal nothing |
| M056 | f0045 | morning | at_plastic | 9.0 | M-clear | dark disc in grass; thermal hot blob |
| M057 | f0046 | morning | at_plastic | 8.7 | M-clear | dark ringed disc; thermal hot blob |
| M058 | f0046 | morning | at_metal | 8.2 | M-clear | pale disc in shadow patch; thermal nothing |
| M059 | f0047 | morning | at_plastic | 8.2 | M-clear | dark ringed disc, moderate contrast; thermal hot blob |
| M060 | f0047 | morning | at_metal | 8.7 | M-clear | pale disc in shadow patch; thermal nothing |
| M061 | f0048 | morning | at_plastic | 9.0 | M-clear | bright whitish disc; thermal ring; log-odds +7.0 yet missed |
| M062 | f0048 | morning | at_plastic | 8.0 | M-lowcontrast | pale grey patch in shadow, outline unclear (zoomed, uncertain); thermal nothing |
| M063 | f0048 | morning | at_plastic | 7.7 | M-lowcontrast | dark faint disc; thermal hot blob |
| M064 | f0048 | morning | at_metal | 7.9 | M-clear | pale disc in shadow; thermal nothing |
| M065 | f0049 | morning | at_plastic | 9.0 | M-clear | dark ringed disc; thermal hot blob |
| M066 | f0049 | morning | at_metal | 6.2 | M-clear | small pale disc; thermal nothing |
| M067 | f0049 | morning | ap_plastic | 4.2 | M-tiny | small dark blob in shadow (zoomed); thermal nothing |
| M068 | f0050 | morning | at_plastic | 6.9 | M-clear | dark disc; thermal hot blob |
| M069 | f0050 | morning | at_plastic | 7.0 | M-lowcontrast | beige square-ish patch, grass tone (zoomed); thermal hot blob |
| M070 | f0050 | morning | at_metal | 7.5 | M-lowcontrast | faint dark spot among grass, uncertain (zoomed); thermal hot streak |
| M071 | f0050 | morning | at_metal | 6.2 | M-clear | pale disc with dark rim; thermal nothing |
| M072 | f0051 | morning | at_plastic | 8.2 | M-lowcontrast | beige square, same tone as dry grass (zoomed); thermal strong hot blob |
| M073 | f0051 | morning | at_plastic | 7.5 | M-lowcontrast | beige square with dark edge, grass tone (zoomed); thermal hot blob |
| M074 | f0051 | morning | at_metal | 7.0 | M-lowcontrast | yellow-green square-ish blob, soft (zoomed); thermal hot blob |
| M075 | f0051 | morning | at_metal | 7.0 | M-clear | small pale disc with dark rim (zoomed); thermal nothing |
| M076 | f0052 | morning | at_plastic | 6.4 | M-lowcontrast | beige square, grass tone (zoomed); thermal strong hot blob |
| M077 | f0052 | morning | at_metal | 6.2 | M-clear | small pale disc with dark rim; thermal nothing |
| M078 | f0052 | morning | at_metal | 6.5 | M-lowcontrast | faint yellowish blob (zoomed); thermal hot blob |
| M079 | f0053 | morning | at_plastic | 6.4 | M-lowcontrast | dark soft blob in shadow (zoomed); thermal hot blob |
| M080 | f0053 | morning | at_plastic | 7.5 | M-lowcontrast | beige square in grass, grass tone (zoomed); thermal hot blob |
| M081 | f0053 | morning | at_metal | 7.2 | M-lowcontrast | dark greenish blob, soft outline; thermal hot blob |
| M082 | f0053 | morning | at_metal | 6.0 | M-clear | small pale disc with dark rim; thermal nothing |
| M083 | f0054 | morning | at_plastic | 6.7 | M-lowcontrast | beige square, grass tone (zoomed); thermal hot blob |
| M084 | f0054 | morning | at_metal | 5.2 | M-clear | small pale disc, r5; thermal nothing |
| M085 | f0055 | morning | at_plastic | 8.7 | M-lowcontrast | faint beige square, grass tone (zoomed); thermal hot blob |
| M086 | f0055 | morning | at_metal | 7.0 | M-lowcontrast | dark greenish blob; thermal hot streak |
| M087 | f0055 | morning | at_metal | 7.0 | M-clear | small pale disc with dark rim (zoomed); thermal nothing |
| M088 | f0056 | morning | at_plastic | 12.0 | M-clear | green disc with dark rim, dark object beside; thermal hot blob; log-odds +11.8 yet missed |
| M089 | f0056 | morning | ap_plastic | 6.6 | M-clear | dark square in shadow; thermal nothing |
| M090 | f0056 | morning | at_metal | 12.5 | M-clear | grey metallic disc; thermal ring |
| M091 | f0057 | morning | ap_plastic | 7.0 | M-clear | dark square in shadow; thermal nothing |
| M092 | f0058 | morning | at_metal | 12.7 | M-clear | grey metallic disc; thermal ring |
| M093 | f0058 | morning | ap_plastic | 7.9 | M-clear | dark square in shadow; thermal nothing |
| M094 | f0059 | morning | ap_plastic | 6.7 | M-clear | dark square in shadow; thermal nothing |
| M095 | f0059 | morning | at_metal | 13.2 | M-clear | grey metallic disc; thermal faint ring |
| M096 | f0061 | morning | at_metal | 9.2 | M-clear | grey metallic disc; thermal nothing |
| M097 | f0062 | morning | at_metal | 9.2 | M-clear | grey metallic disc; thermal faint/nothing |
| M098 | f0062 | morning | at_plastic | 10.2 | M-clear | concentric-ring disc; thermal hot blob |
| M099 | f0063 | morning | at_metal | 8.5 | M-clear | grey metallic disc; thermal nothing |
| M100 | f0064 | morning | at_metal | 11.2 | M-border | grey disc next to bottom border; thermal nothing |
| M101 | f0065 | morning | at_plastic | 13.7 | M-clear | large rotated beige square, sharp shadowed edges (zoomed); thermal hot corner |
| M102 | f0065 | morning | at_metal | 10.7 | M-clear | grey metallic disc; thermal nothing |
| M103 | f0066 | morning | at_metal | 7.2 | M-clear | grey metallic disc; thermal nothing |
| M104 | f0066 | morning | at_plastic | 8.0 | M-clear | dark ringed disc; thermal hot blob |
| M105 | f0067 | morning | at_plastic | 9.2 | M-clear | bright whitish disc; thermal hot crescent; log-odds +8.9 yet missed |
| M106 | f0067 | morning | at_plastic | 10.0 | M-clear | dark ringed disc; thermal hot blob |
| M107 | f0067 | morning | at_metal | 8.2 | M-clear | grey metallic disc; thermal nothing |
| M108 | f0068 | morning | at_metal | 7.7 | M-clear | grey metallic disc; thermal nothing |
| M109 | f0068 | morning | at_plastic | 8.2 | M-clear | dark disc, moderate contrast; thermal hot blob |
| M110 | f0069 | morning | at_metal | 7.2 | M-clear | grey disc; thermal nothing |
| M111 | f0070 | morning | at_plastic | 9.4 | M-clear | bright whitish disc; thermal hot crescent; log-odds +7.5 yet missed |
| M112 | f0070 | morning | at_plastic | 8.5 | M-clear | dark ringed disc; thermal hot blob |
| M113 | f0070 | morning | at_plastic | 9.2 | M-clear | beige square, grass tone but shadowed edges (zoomed); thermal hot blob |
| M114 | f0070 | morning | at_metal | 9.0 | M-clear | grey metallic disc; thermal nothing |
| M115 | f0070 | morning | at_metal | 8.2 | M-lowcontrast | dark-greenish soft blob in shadow (zoomed); thermal hot crescent |
| M116 | f0077 | noon | ap_metal | 8.9 | M-clear | pale disc with two dark dots, pale-grass scene; thermal cold disc |
| M117 | f0089 | noon | ap_metal | 11.2 | M-clear | pale disc with dark dots; thermal cold disc |
| M118 | f0091 | noon | ap_metal | 9.4 | M-border | pale disc next to top border; thermal nothing |
| M119 | f0092 | noon | ap_metal | 10.5 | M-clear | pale disc with two dark dots; thermal nothing |
| M120 | f0098 | noon | ap_plastic | 5.6 | M-border | pale blue object cut by right border; thermal faint warm |
| M121 | f0100 | noon | ap_plastic | 7.7 | M-clear | pale green disc on grass; thermal nothing; log-odds +8.2 yet missed |
| M122 | f0102 | noon | ap_plastic | 4.0 | M-tiny | white dot with dark rim; thermal cluttered; log-odds +2.7 yet missed |
| M123 | f0102 | noon | at_metal | 13.0 | M-clear | large pale disc with concentric ring; thermal ring offset up-right; log-odds +14.9 yet missed |
| M124 | f0106 | noon | ap_metal | 5.7 | M-clear | small pale disc with two dark dots (button-like); thermal cold disc |
| M125 | f0107 | noon | ap_metal | 5.7 | M-clear | small pale disc with dark dots; thermal cold disc |
| M126 | f0108 | noon | ap_metal | 6.0 | M-clear | small pale disc with dark dots, fainter; thermal cold patch |
| M127 | f0109 | noon | ap_metal | 6.7 | M-clear | small pale disc with dark dots; thermal cold disc |
| M128 | f0110 | noon | ap_metal | 6.0 | M-border | small disc next to bottom border; thermal cold patch |
| M129 | f0111 | noon | ap_metal | 5.7 | M-clear | small pale disc with dark dots; thermal cold disc |
| M130 | f0112 | noon | at_plastic | 6.3 | M-border | pale disc cut by bottom border; thermal hot blob |
| M131 | f0112 | noon | ap_metal | 6.2 | M-clear | small pale disc with dark dots; thermal cold disc |
| M132 | f0113 | noon | at_plastic | 8.5 | M-border | disc cut by top border; thermal nothing |
| M133 | f0117 | noon | ap_plastic | 4.5 | M-tiny | faint pale dot; thermal cluttered, nothing |
| M134 | f0117 | noon | ap_plastic | 4.2 | M-tiny | white dot; thermal cluttered, nothing |
| M135 | f0118 | noon | ap_metal | 3.0 | M-tiny | small pale dot; thermal nothing |
| M136 | f0118 | noon | ap_plastic | 3.2 | M-tiny | faint pale dot; thermal nothing |
| M137 | f0118 | noon | ap_plastic | 3.0 | M-tiny | white dot; thermal cluttered, nothing |
| M138 | f0118 | noon | ap_metal | 4.0 | M-tiny | tiny ring; thermal cluttered, nothing |
| M139 | f0119 | noon | ap_metal | 3.7 | M-tiny | tiny ring; thermal cluttered, maybe cold spot |
| M140 | f0120 | noon | ap_metal | 4.2 | M-tiny | tiny ring; thermal cluttered, maybe cold spot |
| M141 | f0121 | noon | ap_metal | 4.5 | M-tiny | tiny ring; thermal cluttered, nothing clear |
| M142 | f0121 | noon | at_plastic | 5.6 | M-border | faint disc at top border; thermal nothing |
| M143 | f0122 | noon | ap_metal | 5.0 | M-tiny | small ring ~10 px, borderline resolvable; thermal cluttered |
| M144 | f0123 | noon | ap_metal | 5.2 | M-lowcontrast | small faint disc ~8 px with dots (zoomed); thermal cluttered cold patches |
| M145 | f0124 | noon | ap_metal | 4.7 | M-lowcontrast | small faint disc with dots; thermal cluttered cold patches |
| M146 | f0125 | noon | ap_metal | 3.5 | M-tiny | pale dot; thermal nothing |
| M147 | f0125 | noon | ap_plastic | 2.5 | M-tiny | pale dot, r2; thermal hot streaks only |
| M148 | f0125 | noon | ap_plastic | 3.0 | M-tiny | pale dot; another mine-like disc at tile top; thermal streaks |
| M149 | f0125 | noon | ap_metal | 2.2 | M-tiny | pale dot, r2; thermal streaks only |
| M150 | f0126 | noon | ap_plastic | 3.7 | M-tiny | small pale disc ~6 px (zoomed); thermal nothing |
| M151 | f0126 | noon | ap_plastic | 2.7 | M-tiny | pale dot; another disc at tile top; thermal streaks |
| M152 | f0126 | noon | ap_plastic | 2.7 | M-tiny | pale dot; thermal nothing |
| M153 | f0126 | noon | ap_metal | 2.7 | M-tiny | pale dot; thermal streaks only |
| M154 | f0127 | noon | ap_metal | 3.0 | M-tiny | pale dot near left border; thermal nothing |
| M155 | f0130 | noon | ap_plastic | 4.2 | M-clear | small elongated pale rectangle with dark outline; thermal streaks only |
| M156 | f0132 | noon | ap_plastic | 4.7 | M-clear | elongated pale rectangle ~9x4 px, dark outline (zoomed); thermal nothing |
| M157 | f0132 | noon | ap_plastic | 3.0 | M-tiny | faint pale dot; thermal streaks only |
| M158 | f0133 | noon | ap_plastic | 5.0 | M-clear | elongated pale rectangle, dark outline (zoomed); thermal nothing |
| M159 | f0133 | noon | ap_plastic | 4.2 | M-tiny | small pale disc ~6 px (zoomed); thermal nothing |
| M160 | f0133 | noon | ap_plastic | 2.7 | M-tiny | faint dot; thermal streaks only |
| M161 | f0134 | noon | ap_plastic | 3.7 | M-tiny | faint dot; thermal nothing |
| M162 | f0134 | noon | at_metal | 8.5 | M-clear | pale metallic disc; thermal nothing |
| M163 | f0135 | noon | ap_plastic | 3.5 | M-tiny | faint pale dot; thermal nothing |
| M164 | f0135 | noon | ap_plastic | 2.5 | M-tiny | pale dot, r2; thermal nothing |
| M165 | f0136 | noon | ap_plastic | 4.7 | M-clear | small elongated pale rectangle; thermal faint warm spot |
| M166 | f0136 | noon | ap_plastic | 3.7 | M-tiny | pale dot; thermal streaks only |
| M167 | f0136 | noon | ap_plastic | 3.0 | M-tiny | barely visible dot (uncertain); thermal streaks only |
| M168 | f0136 | noon | at_metal | 7.2 | M-clear | pale disc, small dark object touching top (zoomed); thermal faint cold |
| M169 | f0137 | noon | at_metal | 6.5 | M-clear | pale disc, dark object at top; thermal cold disc |
| M170 | f0137 | noon | at_plastic | 8.7 | M-clear | disc with pale bar across (handle?); thermal nothing |
| M171 | f0138 | noon | at_metal | 6.7 | M-clear | pale disc, dark object at top; thermal cold disc |
| M172 | f0138 | noon | ap_plastic | 4.7 | M-clear | small elongated pale rectangle; thermal cluttered |
| M173 | f0138 | noon | ap_plastic | 3.7 | M-tiny | faint dot; thermal streaks only |
| M174 | f0138 | noon | ap_plastic | 3.0 | M-tiny | faint dot; thermal streaks only |
| M175 | f0139 | noon | ap_plastic | 5.2 | M-tiny | bright white dot with dark rim; thermal streaks only |
| M176 | f0140 | noon | ap_metal | 6.0 | M-lowcontrast | faint pale disc with dots, soil tone (zoomed); thermal cold disc |
| M177 | f0140 | noon | ap_plastic | 5.2 | M-tiny | white dot near top border; another disc below; thermal cluttered |
| M178 | f0141 | noon | ap_metal | 7.5 | M-clear | pale disc with dark outline (zoomed); thermal cold disc |
| M179 | f0142 | noon | ap_metal | 5.7 | M-clear | pale disc with shadow side; thermal cold disc |
| M180 | f0142 | noon | ap_plastic | 4.5 | M-tiny | bright white dot; thermal cluttered |
| M181 | f0144 | noon | ap_metal | 3.0 | M-tiny | tiny dot, r3; thermal nothing |
| M182 | f0144 | noon | ap_plastic | 6.2 | M-clear | small elongated pale rectangle; thermal nothing |
| M183 | f0144 | noon | ap_plastic | 4.2 | M-tiny | faint dot; thermal nothing |
| M184 | f0145 | noon | ap_plastic | 4.2 | M-tiny | faint dot; thermal nothing |
| M185 | f0145 | noon | ap_metal | 4.0 | M-tiny | small dark-rimmed dot; thermal nothing |
| M186 | f0146 | noon | ap_metal | 4.2 | M-tiny | faint dot; thermal cluttered |
| M187 | f0146 | noon | ap_plastic | 6.1 | M-clear | small elongated pale rectangle; thermal nothing |
| M188 | f0146 | noon | ap_plastic | 5.0 | M-tiny | small faint disc ~7 px (zoomed); thermal nothing |
| M189 | f0146 | noon | ap_plastic | 4.0 | M-tiny | faint dot; thermal nothing |
| M190 | f0148 | noon | ap_metal | 5.2 | M-lowcontrast | faint small disc, soil tone (zoomed); thermal cold blob |
| M191 | f0149 | noon | ap_plastic | 5.9 | M-clear | small elongated pale rectangle; thermal nothing |
| M192 | f0149 | noon | ap_plastic | 4.0 | M-tiny | faint small disc; thermal streaks only |
| M193 | f0149 | noon | ap_plastic | 3.2 | M-tiny | faint dot; thermal streaks only |
| M194 | f0150 | noon | at_metal | 6.9 | M-clear | pale disc, dark dot above; thermal cold disc |
| M195 | f0150 | noon | ap_plastic | 5.5 | M-clear | small elongated pale rectangle; thermal warm streak nearby |
| M196 | f0150 | noon | ap_plastic | 2.7 | M-tiny | faint dot; thermal streaks only |
| M197 | f0150 | noon | ap_plastic | 3.5 | M-tiny | faint dot; thermal streaks only |
| M198 | f0151 | noon | ap_plastic | 5.2 | M-clear | small elongated pale rectangle; thermal warm spot nearby |
| M199 | f0151 | noon | ap_plastic | 5.4 | M-tiny | faint small disc; thermal streaks only |
| M200 | f0151 | noon | ap_plastic | 5.0 | M-tiny | small faint dot (zoomed); thermal nothing |
| M201 | f0151 | noon | ap_metal | 5.7 | M-lowcontrast | small faint disc with dots, soil tone (zoomed); thermal nothing |
| M202 | f0152 | noon | ap_plastic | 5.4 | M-clear | small elongated pale rectangle; thermal faint warm spot |
| M203 | f0152 | noon | ap_plastic | 5.2 | M-tiny | small faint disc; thermal streaks only |
| M204 | f0152 | noon | ap_plastic | 3.9 | M-tiny | faint dot; thermal streaks only |
| M205 | f0153 | noon | ap_plastic | 5.7 | M-clear | small elongated pale rectangle; thermal faint warm spot |
| M206 | f0153 | noon | ap_plastic | 4.5 | M-tiny | faint dot; thermal nothing |
| M207 | f0153 | noon | ap_plastic | 4.2 | M-invisible | no object resolvable at centre (zoomed, uncertain); thermal nothing |
| M208 | f0154 | noon | ap_metal | 8.5 | M-clear | disc with dark outline and two holes; similar disc beside; thermal faint cold |
| M209 | f0155 | noon | ap_metal | 7.7 | M-clear | disc with dark outline; similar object beside; thermal nothing |
| M210 | f0160 | afternoon | ap_metal | 6.5 | M-clear | bright white oval/lumpy object on grey grass (zoomed); thermal nothing |
| M211 | f0161 | afternoon | ap_metal | 5.9 | M-clear | bright white lumpy object near left border; thermal nothing |
| M212 | f0163 | afternoon | ap_metal | 5.7 | M-clear | bright white lumpy object; thermal nothing |
| M213 | f0164 | afternoon | ap_metal | 3.5 | M-tiny | small pale-cyan dot; thermal nothing |
| M214 | f0164 | afternoon | ap_metal | 3.7 | M-tiny | small white dot; thermal nothing |
| M215 | f0166 | afternoon | ap_metal | 5.9 | M-clear | bright white lumpy object; thermal nothing |
| M216 | f0167 | afternoon | ap_metal | 5.2 | M-clear | small bright white square-ish object in grass (zoomed); thermal nothing |
| M217 | f0167 | afternoon | ap_metal | 5.5 | M-lowcontrast | white object on pale grass, soft contrast; thermal nothing |
| M218 | f0168 | afternoon | ap_metal | 4.5 | M-tiny | small white dot in dark grass; thermal nothing |
| M219 | f0172 | afternoon | at_plastic | 7.9 | M-border | disc cut by top border; thermal nothing |
| M220 | f0178 | afternoon | at_plastic | 15.9 | M-clear | large pale square on grass; thermal hot square outline; log-odds +6.9 yet missed |
| M221 | f0180 | afternoon | ap_metal | 4.0 | M-border | white dot next to top border; thermal nothing |
| M222 | f0181 | afternoon | ap_plastic | 4.9 | M-clear | small grey-white rectangular object, near top edge (zoomed); thermal nothing |
| M223 | f0183 | afternoon | at_plastic | 8.9 | M-lowcontrast | faint ring outline, interior soil tone; thermal warm crescent |
| M224 | f0184 | afternoon | ap_plastic | 6.0 | M-lowcontrast | faint ring outline; thermal warm blob |
| M225 | f0184 | afternoon | ap_plastic | 3.0 | M-tiny | white dot near top edge; thermal nothing |
| M226 | f0185 | afternoon | ap_plastic | 6.0 | M-lowcontrast | faint ring outline; thermal warm blob |
| M227 | f0186 | afternoon | ap_plastic | 6.0 | M-lowcontrast | very faint ring outline (zoomed); thermal warm blob, offset left |
| M228 | f0187 | afternoon | at_plastic | 7.7 | M-clear | grey square with shadow; thermal nothing |
| M229 | f0187 | afternoon | ap_plastic | 3.0 | M-tiny | white dot; thermal warm blob below centre |
| M230 | f0187 | afternoon | at_plastic | 6.2 | M-lowcontrast | faint ring outline; thermal hot streaks |
| M231 | f0188 | afternoon | ap_plastic | 6.7 | M-lowcontrast | very faint ring outline; thermal warm crescent |
| M232 | f0189 | afternoon | ap_plastic | 6.7 | M-lowcontrast | faint ring outline; thermal warm blob |
| M233 | f0189 | afternoon | ap_metal | 3.0 | M-tiny | white dot; thermal warm blob below |
| M234 | f0190 | afternoon | ap_plastic | 5.7 | M-lowcontrast | faint ring outline, soil tone (zoomed); thermal warm blob offset left |
| M235 | f0190 | afternoon | at_plastic | 5.5 | M-lowcontrast | ring outline, moderate; thermal warm blob |
| M236 | f0191 | afternoon | at_plastic | 5.2 | M-clear | small white oval (zoomed); thermal faint warm, offset left |
| M237 | f0191 | afternoon | at_plastic | 5.0 | M-border | white dot near top border; thermal nothing |
| M238 | f0192 | afternoon | at_plastic | 5.0 | M-clear | small white oval; thermal nothing |
| M239 | f0194 | afternoon | at_plastic | 5.2 | M-clear | white elongated oval; thermal nothing |
| M240 | f0194 | afternoon | at_plastic | 4.5 | M-tiny | white dot, image blurred; thermal flat, faint warm dot |
| M241 | f0194 | afternoon | at_plastic | 4.7 | M-tiny | white oval, blurred image; thermal flat |
| M242 | f0194 | afternoon | at_plastic | 5.2 | M-lowcontrast | faint blurred pale rectangle (zoomed); thermal flat |
| M243 | f0195 | afternoon | at_plastic | 4.5 | M-tiny | white dot; thermal flat |
| M244 | f0195 | afternoon | at_plastic | 3.5 | M-tiny | small ring dot near top edge; thermal flat |
| M245 | f0195 | afternoon | at_plastic | 3.9 | M-border | white ring dot at top border; thermal flat |
| M246 | f0196 | afternoon | at_plastic | 3.5 | M-tiny | white dot; thermal flat |
| M247 | f0196 | afternoon | at_plastic | 4.5 | M-tiny | small ring dot; thermal flat |
| M248 | f0196 | afternoon | at_plastic | 3.5 | M-tiny | white dot near top edge; thermal flat |
| M249 | f0196 | afternoon | at_plastic | 2.7 | M-tiny | faint dot, r3; thermal flat |
| M250 | f0197 | afternoon | at_plastic | 4.4 | M-tiny | blurred white dash; thermal flat |
| M251 | f0197 | afternoon | at_plastic | 4.4 | M-tiny | white oval ~6 px, blurred; thermal flat |
| M252 | f0197 | afternoon | at_plastic | 4.6 | M-tiny | blurred white oval near top edge; thermal flat |
| M253 | f0197 | afternoon | at_plastic | 4.0 | M-lowcontrast | faint blurred pale patch (zoomed); thermal flat |
| M254 | f0198 | afternoon | ap_metal | 4.0 | M-tiny | white dot with shadow; thermal cluttered |
| M255 | f0200 | afternoon | ap_plastic | 5.5 | M-clear | dark disc ~10 px with bright white centre (zoomed); thermal nothing |
| M256 | f0201 | afternoon | ap_plastic | 6.2 | M-clear | dark disc with bright white centre (zoomed); thermal nothing |
| M257 | f0202 | afternoon | ap_plastic | 6.5 | M-clear | dark disc with white centre, near right edge; thermal nothing |
| M258 | f0204 | afternoon | ap_plastic | 5.0 | M-tiny | white dot, weak dark rim; thermal cluttered |
| M259 | f0204 | afternoon | ap_plastic | 5.5 | M-tiny | white dot; thermal cluttered |
| M260 | f0204 | afternoon | ap_plastic | 6.0 | M-clear | dark disc with bright white centre (zoomed); thermal nothing |
| M261 | f0205 | afternoon | ap_metal | 5.2 | M-tiny | white dot; thermal nothing |
| M262 | f0205 | afternoon | ap_plastic | 6.4 | M-clear | dark disc with white centre; thermal nothing |
| M263 | f0205 | afternoon | ap_plastic | 6.0 | M-tiny | white dot; thermal nothing |
| M264 | f0206 | afternoon | ap_plastic | 6.2 | M-clear | white centre in small dark disc; thermal nothing |
| M265 | f0206 | afternoon | ap_plastic | 4.7 | M-tiny | white dot; thermal nothing |
| M266 | f0206 | afternoon | at_plastic | 9.5 | M-clear | ring with pale bar across; thermal warm blob offset left |
| M267 | f0206 | afternoon | at_plastic | 5.0 | M-tiny | white dot with dark rim; thermal nothing |
| M268 | f0208 | afternoon | at_plastic | 9.7 | M-clear | pale square, sharp; thermal nothing; log-odds +4.4 yet missed |
| M269 | f0208 | afternoon | at_plastic | 6.5 | M-clear | blue disc with white rim; thermal warm patch; log-odds +12.9 yet missed |
| M270 | f0208 | afternoon | ap_plastic | 4.7 | M-tiny | white dot; thermal warm blob above; log-odds +1.4 yet missed |
| M271 | f0208 | afternoon | ap_plastic | 5.2 | M-clear | white centre in small dark disc; thermal nothing |
| M272 | f0208 | afternoon | ap_plastic | 8.2 | M-clear | ring with pale bar across; thermal warm blob offset left |
| M273 | f0208 | afternoon | ap_plastic | 5.4 | M-tiny | white dot; thermal nothing |
| M274 | f0208 | afternoon | at_metal | 7.5 | M-lowcontrast | grey disc with thin ring outline, grey on grey (zoomed); thermal warm spot below |
| M275 | f0209 | afternoon | ap_plastic | 5.0 | M-tiny | white dot with dark rim; thermal nothing |
| M276 | f0209 | afternoon | ap_plastic | 5.5 | M-tiny | small dark ring with white centre ~7 px (zoomed); thermal nothing |
| M277 | f0210 | afternoon | ap_plastic | 4.8 | M-clear | ring with pale bar across; thermal warm blob offset left |
| M278 | f0210 | afternoon | ap_plastic | 4.5 | M-tiny | faint white dot; thermal nothing |
| M279 | f0211 | afternoon | at_plastic | 8.7 | M-lowcontrast | faint ring with bright bar (zoomed); thermal warm blob below-left |
| M280 | f0212 | afternoon | ap_plastic | 7.0 | M-tiny | small white dot with dark rim; thermal nothing |
| M281 | f0213 | afternoon | ap_plastic | 5.2 | M-clear | small white object in grass; thermal nothing |
| M282 | f0213 | afternoon | ap_plastic | 6.6 | M-clear | pale oval in pale grass, moderate contrast (zoomed); thermal nothing |
| M283 | f0217 | afternoon | at_plastic | 20.2 | M-border | very large pale disc touching left frame edge (flag 0); thermal hot crescent |
| M284 | f0217 | afternoon | ap_metal | 6.2 | M-clear | small white object in grass near top edge; thermal nothing |

### False alarms

| id | frame | time | cand r | log-odds | category | remark |
|---|---|---|---|---|---|---|
| F000 | f0006 | morning | 9.5 | 4.36 | F-mine | dark green marked disc; thermal hot ring; same-looking object as F018/F020 |
| F001 | f0009 | morning | 3.1 | 0.64 | F-border | bright blue-white dot ~5 px from left edge (zoomed) |
| F002 | f0014 | morning | 23.3 | 0.61 | F-vegetation | large pale grass tuft; thermal warm patch |
| F003 | f0020 | morning | 6.1 | 1.42 | F-mine | yellow-green ringed disc, like M048 type (uncertain, zoomed); thermal nothing |
| F004 | f0026 | morning | 6.1 | 1.55 | F-hole | dark round hole in grass (zoomed); thermal strong hot blob |
| F005 | f0032 | morning | 4.9 | 4.15 | F-thermal | faint yellowish speck; strong hot blob, at-plastic-like (zoomed) |
| F006 | f0043 | morning | 11.9 | 12.51 | F-other | pale animal/person part on dark blue equipment; thermal body-hot |
| F007 | f0043 | morning | 4.9 | 0.29 | F-other | dark blue equipment/case with red item at frame corner area |
| F008 | f0057 | morning | 9.5 | 2.46 | F-mine | yellow-green ringed disc, mine-like (uncertain, zoomed); thermal nothing |
| F009 | f0058 | morning | 3.1 | 0.89 | F-thermal | nothing distinct in visible; thermal hot blob |
| F010 | f0060 | morning | 23.3 | 0.24 | F-vegetation | grass tufts, large candidate r23; thermal cluttered |
| F011 | f0063 | morning | 6.1 | 0.36 | F-mine | yellow-green ringed blob, mine-like (uncertain, zoomed); thermal nothing |
| F012 | f0066 | morning | 7.6 | 7.2 | F-thermal | faint greenish speck at shadow edge; strong hot blob (zoomed) |
| F013 | f0066 | morning | 6.1 | 3.32 | F-mine | beige square-ish patch like missed atp squares (zoomed); thermal hot blob |
| F014 | f0067 | morning | 7.6 | 5.87 | F-thermal | faint greenish speck; strong hot blob; same spot as F012 |
| F015 | f0068 | morning | 4.9 | 5.41 | F-thermal | faint greenish speck; strong hot blob; recurring spot |
| F016 | f0069 | morning | 9.5 | 0.34 | F-vegetation | grass tuft; thermal cluttered |
| F017 | f0070 | morning | 4.9 | 4.73 | F-thermal | faint greenish speck; strong hot blob; recurring spot |
| F018 | f0071 | morning | 7.6 | 11.25 | F-mine | dark green marked disc; thermal hot ring |
| F019 | f0072 | morning | 9.5 | 5.92 | F-mine | yellowish cylinder beside dark hole (zoomed); thermal hot blob |
| F020 | f0072 | morning | 7.6 | 2.58 | F-mine | dark green marked disc; thermal hot crescent |
| F021 | f0074 | morning | 7.6 | 2.08 | F-mine | pale ringed disc with dark centre (zoomed); thermal hot blob |
| F022 | f0075 | morning | 7.6 | 1.35 | F-hole | dark holes in shadow; thermal nothing |
| F023 | f0095 | noon | 4.9 | 0.71 | F-stone | pale stone-like object on grass; thermal cluttered |
| F024 | f0096 | noon | 6.1 | 0.52 | F-stone | pale flat stone/leaf on grass; thermal warm cluster |
| F025 | f0097 | noon | 7.6 | 3.12 | F-stone | pale flat stone/leaf (same object as F024?); thermal warm cluster |
| F026 | f0107 | noon | 7.6 | 1.63 | F-soil | soil/grass texture, nothing distinct (uncertain, zoomed); thermal cluttered |
| F027 | f0143 | noon | 3.1 | 0.88 | F-stone | small white fleck on grass (zoomed); thermal cluttered |
| F028 | f0147 | noon | 3.1 | 0.83 | F-mine | small round disc with dots, like ap_metal type (zoomed); thermal cluttered |
| F029 | f0157 | noon | 23.3 | 0.48 | F-vegetation | grass, large candidate r23; thermal warm arc |
| F030 | f0160 | afternoon | 7.6 | 1.29 | F-hole | dark hole in grass (zoomed); thermal hot blob |
| F031 | f0161 | afternoon | 6.1 | 2.29 | F-hole | dark hole in grass; thermal hot blob; same hole as F030 |
| F032 | f0162 | afternoon | 7.6 | 1.48 | F-hole | dark hole in grass; thermal hot blob; recurring |
| F033 | f0163 | afternoon | 7.6 | 0.36 | F-hole | dark hole in grass; thermal hot blob; recurring |
| F034 | f0171 | afternoon | 3.1 | 1.99 | F-mine | white rectangular object with shadow, man-made look (uncertain, zoomed) |
| F035 | f0176 | afternoon | 3.1 | 0.68 | F-stone | small pale stone near bottom edge; thermal nothing |
| F036 | f0187 | afternoon | 4.9 | 0.28 | F-mine | disc with ring outline, like faint-ring app (zoomed); thermal nothing |
| F037 | f0197 | afternoon | 7.6 | 5.44 | F-thermal | blurred frame, nothing visible; thermal warm spot |
| F038 | f0207 | afternoon | 4.9 | 0.54 | F-mine | small blue-grey rectangle with shadow (uncertain, zoomed) |
| F039 | f0213 | afternoon | 6.1 | 0.83 | F-thermal | faint dark patch only near top edge; thermal hot blob (zoomed) |
| F040 | f0213 | afternoon | 6.1 | 0.67 | F-soil | brownish bare soil patch; thermal warm blob |
| F041 | f0216 | afternoon | 7.6 | 3.71 | F-mine | olive-green disc in grass, white curved debris beside (zoomed); thermal hot blob |
| F042 | f0217 | afternoon | 9.5 | 7.34 | F-border | olive mine-like disc cut by bottom border; thermal hot |

## 3. Observations

1. **Many misses are plainly visible.** 134/285 are M-clear. Morning has the most (75), mostly at_metal grey discs with a specular highlight (e.g. M011, M022, M026, M090, M096–M108, M114). Their thermal signature is a ring or nothing. Morning at_plastic concentric-ring discs are also missed although they show a hot blob or crescent (M030–M045, M052, M098).
2. **12 misses have log-odds >= 0.** The operator answered, but the answer did not match the box. All are very obvious objects (M054, M061, M105, M111 whitish discs; M088; M123 large disc; M220, M268 pale squares; M269 blue disc; M121, M122, M270). This points to the answer point or the matching, not to detection. In M123 and M283 the thermal ring looks shifted against the visible disc, and some afternoon thermal blobs sit left of centre (M227, M234, M266, M272). I am not sure about this.
3. **Shapes that do not fit a disc template recur:** beige squares in grass tone with a strong hot blob (M072–M085, M101, M113); small elongated rectangles at noon (M155–M205); faint ring outlines in afternoon soil with a warm blob (M223–M235); dark discs with a white centre (M255–M271); dark squares in shadow (M024, M089–M094).
4. **Size limit:** 80 M-tiny, almost all noon/afternoon AP plus at_plastic in f0191–f0197. In f0194–f0197 the visible image is blurred and the thermal is nearly flat (M240–M253).
5. **False alarms:** 14/43 look like real, unboxed mines (F000/F018/F020 the same green marked disc; F021, F028, F036, F041). Recurring clutter: dark holes with a hot blob (F030–F033, the same hole), green specks with a hot blob in f0066–f0070 (F012–F017, possibly an unannotated mine), pale stones (F023–F025), and large grass candidates with r23 (F002, F010, F029). F006/F007 show equipment and a warm body.
