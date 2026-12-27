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
 'A':'018v 018y 022y 023y 028y 035y 036r 036y 038y 040 043 050y 053y 095 109 114 115 124 138 143 144 348a 359b 369b 050s 035s 023s 038s 018s w43 v09 w04 u04 w24 w95 019y 019s 133 028s 053s v15 v33 v43',
 'B':'002 017y 019 023 034y 037y 042 042q 042r 042y 045y 046y 052 053 090 099y 107 120 163 354a 355b 394a 395b 427b w42 v07 w02 w52 046s 034s v20',
 'D':'022x 022s','E':'004 x04',
 'F':'002x 002s 003 012 024 025y 025s 097 108 126 139 396a v26 v08 w03 w12'}.items() for b in l.split()}
_H,_M,_L=.05859375,.046875,.029296875   # how far the armour's back lies above the plain horse decides the raise of the hip colliders
RAISE={'CD_290':_H,'CD_291':_H,'CD_276':_M,'CD_283':_M,'CD_288':_M,'CD_293':_M,'CD_292':_M,'CD_285':_M,'CD_289':_M,'CD_282':_M,'CD_298':_L,'CD_279':_L}
# Ornius, wyvern and the elephant: class A (a joint radius of .1875 threw the capes up to the shoulders and cleared no more: blendwork/rider_outfits,
# 2026-12-25), and the pegasus family, whose back is narrow between the wings (F with the radius of C)
AIR=(6.0,.0703125);WINGS=(6.0,.125);BROAD=(6.0,.0703125)
FLYERS={'CD_'+b for b in ('002 002x 003 004 009 012 017q 017y 018v 019 020y 022x 022y 023 023y 024 025y 028y 029y 030y 033y 034y 036 036y 037 038y 043y 047y 051y 052y 053 053y 086 088y 089 090 097 099 107 '
 '108 109 114 115 120 124 126 130 133 138 139 143 144 163 164 304a 348a 358a 359b 393b 426a 427b x04 '
 'w02 002s 023s 025s 033s 038s v07 v09 v26 020s 022s 028s 034s 047s 051s 052s 053s v08 v15 v20 v33 v43 v64 w03 w12 w37 w86 w89 '
 # the copies for the ostrich
 '020t 025t 028t 033t n08 n64 m37 052t m02 n07').split()}
PEGASI={'CD_'+b for b in '002 002x 012 022x 025y 092 097 114 145 163 359b 393b 427b w02 002s 025s 022s v45 w12'.split()}
ORNIUS=('CD_277','CD_281','CD_286','CD_287','CD_295');PEGASUS=('CD_280','CD_294','CD_296');ELEPHANT='CD_284'   # armours; the elephant wears none: its model
SHORT={'CD_'+b for b in 'w04 u04 w24'.split()}   # rider versions with a cape cut short: class A on horses, no setting on other mounts. All others keep the whole cape and the setting of the outfit they were made from
