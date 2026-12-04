"""From the grain table of one image to scored, de-duplicated particles."""
import numpy as np
import score as sc


def particles(o, C, absorb='sol', smin=-4.0):
    """returns S, alive. alive: survives (i) the octave merge, (ii) absorption by the body of a brighter grain:
    same octave: host h0; coarser octaves (h1..h3): host with S_host >= S and, if absorb == 'sol', solidity >= 1/2."""
    S, _, fits = sc.score(o, C)
    pre = S >= smin
    alive = np.zeros(len(o), bool); alive[pre] = sc.merge_octaves(o[pre], S[pre])
    ab = np.zeros(len(o), bool)
    if absorb in ('K', 'K0'):       # resolution criterion: a maximum is its own particle iff its dynamics >= half its height
        ab |= o[:, C['dyn']] < o[:, C['W']]/2
        if absorb == 'K':
            for c in ('h1', 'h2', 'h3'):
                h = o[:, C[c]].astype(int)
                ab |= (h >= 0) & (S[h] >= S) & (o[h, C['leak']] == 0)
    elif absorb != 'none':
        nl = absorb.endswith('nl')
        h = o[:, C['h0']].astype(int); ab |= (h >= 0) & ((o[h, C['leak']] == 0) | (not nl))
        if absorb in ('S', 'sol', 'Snl'):
            for c in ('h1', 'h2', 'h3'):
                h = o[:, C[c]].astype(int); ok = h >= 0
                cond = S[h] >= S
                if absorb == 'sol': cond &= o[h, C['sol']] >= 0.5
                if nl: cond &= o[h, C['leak']] == 0
                ab |= ok & cond
    return S, alive & ~ab, fits
