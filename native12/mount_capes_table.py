"""Outfits, cape settings and armour heights for mount_capes.py. Chosen from blendwork/cape_horses/fit.py: only outfits whose cape
went into the horse or its armour. All numbers have a zero low half as floats (one movz each)."""
CLASSES={           # sideways limit in degrees (0 = none), least joint radius in m
 'A':(6.0,.0703125),
 'B':(0,.0703125),  # these strips stay on the back without a sideways limit
 'C':(6.0,.125),    # wide capes with few strips
 'D':(6.0,.109375),
 'E':(0,.21875),    # Mars: the coat's back is one single strip
 'F':(6.0,.1875),   # still went in with A, B or C (renders of 2026-12-25)
}
# the names with s, w, v and u are rider versions (rider_outfits.py)
BODIES={'CD_'+b:c for c,l in {
 'A':'018v 018y 022y 023y 028y 035y 036r 036y 038y 040 043 050y 053y 095 109 114 115 124 138 143 144 348a 359b 369b  050s 035s 023s 038s 018s 028s w43 v09 w04 u04 w12 w24 022s v15 v43 v45 w95 v20 019y 019s 133',
 'B':'002 017y 019 023 034y 037y 042 042q 042r 042y 045y 046y 052 053 090 099y 107 120 163 354a 355b 394a 395b 427b w42 v07 w02 w52 034s 046s w03 v33 w06 052s w89',
 'D':'022x 053s','E':'004 x04',
 'F':'002x 002s 003 012 024 025y 025s 097 108 126 139 396a v08 v26'}.items() for b in l.split()}
_H,_M,_L=.05859375,.046875,.029296875   # how far the armour's back lies above the plain horse decides the raise of the hip colliders
RAISE={'CD_290':_H,'CD_291':_H,'CD_276':_M,'CD_283':_M,'CD_288':_M,'CD_293':_M,'CD_292':_M,'CD_285':_M,'CD_289':_M,'CD_282':_M,'CD_298':_L,'CD_279':_L}
# Ornius, wyvern and the elephant: class A (a joint radius of .1875 threw the capes up to the shoulders and cleared no more: blendwork/rider_outfits,
# 2026-12-25), and the pegasus family, whose back is narrow between the wings (F with the radius of C)
AIR=(6.0,.0703125);WINGS=(6.0,.125);BROAD=(6.0,.0703125)
FLYERS={'CD_'+b for b in ('002 002x 003 004 009 012 017q 017y 018v 019 020y 022x 022y 023 023y 024 025y 028y 029y 030y 033y 034y 036 036y 037 038y 043y 047y 051y 052y 053 053y 086 088y 089 090 097 099 107 '
 '108 109 114 115 120 124 126 130 133 138 139 143 144 163 164 304a 348a 358a 359b 393b 426a 427b x04 '
 'w02 002s w03 w06 023s 025s 033s 038s 052s 053s w89 v07 v09 v26 ').split()}
PEGASI={'CD_'+b for b in '002 002x 012 022x 025y 092 097 114 145 163 359b 393b 427b w02 002s 025s'.split()}
ORNIUS=('CD_277','CD_281','CD_286','CD_287','CD_295');PEGASUS=('CD_280','CD_294','CD_296');ELEPHANT='CD_284'   # armours; the elephant wears none: its model
SHORT={'CD_'+b for b in 'w04 u04 w12 w24 022s v15 v43 v45 w95 v20'.split()}   # rider versions with a cape cut short: class A on horses, no setting on other mounts
OWN={'CD_'+b for b in '052s 053s v33 w03 w06 w89'.split()}   # rider versions with a class of their own: their shorter skirts leave the cape other places to lie on (renders of 2026-12-25)
