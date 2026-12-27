#!/bin/bash
# check.sh MODELS_DIR CD_... : where a mount shows through a designed outfit or a bit of it comes out of the mount (rider_outfits/solve_touch.py find): all 21 mounted classes, at rest, galloping and attacking.
# Printed per piece: clip, outfit, piece, its height and depth, its bone | mount:h(ole) or i(sland), pixels at 250 a metre, @view. Needs the environment of tview.py
H=$(cd "$(dirname "$0")" && pwd);O=$(mktemp -d);D=$(realpath "$1");shift
export PYTHONPATH=$H/../rider_outfits:$H/../../native12:$H/../../p1rec OMP_NUM_THREADS=1 ARMS="CD_276 CD_279 CD_282 CD_283 CD_285 CD_288 CD_289 CD_290 CD_291 CD_292 CD_293 CD_298 CD_277 CD_281 CD_287 CD_280 CD_296 CD_294 CD_286 CD_295 CD_284"
cd $H/../rider_outfits;for c in IdleLoop:.1,.6 RunLoop:.2,.7 AttackC:.3,.6;do N=2 CLIP=${c%%:*} FR=${c##*:} python3 solve_touch.py find $D $O/${c%%:*}.json "$@" >$O/${c%%:*}.log 2>&1 & done;wait
O=$O python3 - <<'P'
import json,os
for c in('IdleLoop','RunLoop','AttackC'):
    r={};R=json.load(open(os.environ['O']+f'/{c}.json'))
    for m,a,L,D in R:
        if isinstance(L,str):continue   # no such clip for this mount
        for x in L:
            if x[1]!='line' and x[3]>=6:r.setdefault((m,x[4]),[{},D.get(str(x[4]),{})])[0].setdefault(a[3:],[]).append((x[3],x[1][0],x[2]))
    for (m,p),(q,d) in sorted(r.items()):print(c,m,p,'y %s z %s %s'%([d['lo'][1],d['hi'][1]],[d['lo'][2],d['hi'][2]],d['bone'][4:]) if d else '','|',' '.join('%s:%s%d@%d'%(a,max(v)[1],max(v)[0],max(v)[2]) for a,v in q.items()))
P
