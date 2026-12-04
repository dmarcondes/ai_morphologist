## 3. Code constants and literal thresholds that are NOT in the table of constants (40_constants.tex:22-85)

Every one of the 53 rows of the table matches the code (section 4, rows 40:23-40:85; no MISMATCH). Not in the table:

Named constants
- `op/temporal.py:144` `R_LOC = 20.0` (local null of the time rule; the table has only `groups.RLOC`, groups.py:15).
- `op/operator.py:35` `REGION_THRESHOLD = 0.0` (final region score threshold).
- Switches: `op/detect.py:18` `SAT_BORDER = True`, `:19` `ATTACH = True`, `:24` `CROSS = True`, `:25` `BODY = True`;
  `op/operator.py:41` `REGISTERED = True`, `:42` `NEW_BODY = True`, `:44` `FRAME_RULES = 'unregistered'`.
- `op/particles.py:28` `G_STEP = 0.5` appears in the table only inside the G_SHAPE row ("step 0.5"), not as its own row.
- (Not model constants: `op/morpho.py:10` and `op/body.py:17` `CACHE`; `op/body.py:214` `NB = 24`, the column count.)

Literal thresholds and numbers in the code
- detect.py: `:35` air value = mode of `hist[:1000]` and `sat = 4090` (field detection; distinct from L_SAT 4000); `:36` `bgv+40`;
  `:39` `0.005*n` (a live row/column needs 0.5 % tissue pixels); `:52-53` breast mask: `hist[:1000]`, 5x5 mean, `bgv+40`;
  `:64`, `:69` components and holes at half resolution (`[::2, ::2]`, `4*px*px`); `:77` `v[::17]`, `:80` `[::3]` subsampling;
  `:81` class skipped if `h.size < 200`; `:82`, `:84` `1.4826` (MAD factor); `:85` noise-scale floor `1e-3`; `:95` disc `(r+0.25)**2`;
  `:98` `erode=30` and `:154` `max(4, 30//f)`; `:100` Gaussian `1.0` and level smoothing `8.0`; `:101` DoG second scale `2.0`;
  `:103` `me.sum() < 10000`; `:105` 4097 grey levels; `:115`/`:148` grid pitch `q = 2**N_OCT` = 16 (trim of the field);
  `:159` `GRID//2` offset; `:166` 3x3 dilation for the rim; `:180` coarse mask `> 0.99`.
- body.py: `:76` ring area step `max(2, L/2)`; `:94`, `:96` edge = rings with `G >= 0.5*G*`; `:97` `0.761`; `:204`, `:270` at most
  600 rings; `:282` chains under 3 pixels skipped; `:286` `1e-4`; `:308` `ext == 2` bar (unused with EXTENT = 1); `:335`, `:337`
  half-height resolution `0.5`; `:374` fewer than 30 chains -> `b = 0.5`; `:375` floor of the sharpness scale `0.25`; `:396`
  `E.sum() < 9`; `:402` half height `0.5`; `:417` chain cap `1.5*amax_body`; `:433` `eye(2)/12`, `:434` `4*sqrt` (axes).
- particles.py: `:46` slope beyond the table from `g[-5]..g[-1]` over `4*G_STEP` ("last two units"); `:47` exponential `-x` below 0
  (below T0); `:55` empty cell -> `(1, b0)`; `:83` only octaves `<= 1` scored; `:95` resolved grain `dyn >= W/2`.
- morpho.py: `:23` `0.70710678` (diagonal extent).
- groups.py: `:35` initial `9.0`; `:40`, `:43`, `:67` area floors `1.0`; `:44` `pg = min(ar/A, 0.5)` (cap of the global probability)
  and `pl = min(ar/aR, 1.0)`; `:71`-`:72` `max(A-ar, ar)`; `:77` `eps=0.0` (NFA < 1); `:95` clear radius `max(CLEAR, r)`.
- temporal.py: `:50` chest side from 3 border columns; `:59` `prom <= 0`; `:66` rows within `1.0` mm of the maximal depth; `:105`
  object area `d >= MARGIN_MM + W_SE*q/GRID`; `:114` `R = tol + 3*rg + rho`; `:118` area floor `pi*rho^2`; `:123` cost `1e3`;
  `:137` `nfa <= 1.0` (threshold of rule old); `:164` 1-mm shift bins `int(2*T_MAX)`; `:165` 1-degree rotation steps; `:170`
  3x3 smoothing of the vote; `:178`, `:296` area floors `1.0`; `:215` hard core `2*RES`; `:341` `pi = (uR+0.5)/(uR+uQ+1.0)`;
  `:364` `1e-9`.
- views.py: `:33` band fraction floor `1e-3`; `:45` scores floored at `0.0`.
- operator.py: `:76` drawn radius `d.min()/2 - 1`; `:78` drawn radius at least `3.0` px; `:126` single-image exam gets
  `E_SINGLE+E_PAIR`; `:146` new body suppressed within `groups.SUP` (15 mm) of an answer; `:179` `max(mu1, 1e-3)`.
