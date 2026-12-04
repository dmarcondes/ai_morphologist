#!/bin/bash
# Reviewer P, reply 1: figures cited in reports/REVIEW_P_1_reply1.md -> /tmp/rp/fig/
P="python3 reviews/P1_panels.py"; F=/tmp/rp/fig; mkdir -p $F
$P $F/w38_grown.png "w38 grown body: CC recent, CC prior, MLO recent, MLO prior" w38:CC_recent:1676:2669:60 w38:CC_prior:1810:2516:60 w38:MLO_recent:2143:2343:60 w38:MLO_prior:2193:2343:60
$P $F/grown_two.png "grown bodies: w09 CC target (missed) recent | prior; w38 CC not a target recent | prior" w09:CC_recent:900:191:60 w09:CC_prior:1086:280:60 w38:CC_recent:1676:2669:60 w38:CC_prior:1810:2516:60
$P $F/w31_old.png "w31 MLO: recent (668,2477), prior (918,2822); wide recent, wide prior" w31:MLO_recent:668:2477:50 w31:MLO_prior:918:2822:50 w31:MLO_recent:668:2477:250 w31:MLO_prior:918:2822:250
$P $F/w38_loss.png "w38 ring, unchanged, half-height area halved: CC recent, CC prior, MLO recent, MLO prior" w38:CC_recent:1850:2889:60 w38:CC_prior:1981:2761:60 w38:MLO_recent:2301:2671:60 w38:MLO_prior:2397:2647:60
