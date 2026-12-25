"""Outfits, cape settings and armour heights for mount_capes.py. Chosen from blendwork/cape_horses/fit.py: only outfits whose cape
went into the horse or its armour. All numbers have a zero low half as floats (one movz each)."""
CLASSES={           # sideways limit in degrees (0 = none), least joint radius in m
 'A':(6.0,.0703125),
 'B':(0,.0703125),  # these strips stay on the back without a sideways limit
 'C':(6.0,.125),    # wide capes with few strips
 'D':(6.0,.109375),
 'E':(0,.21875),    # Mars: the coat's back is one single strip
}
# the names with s, w, v and u are rider versions (rider_outfits.py)
BODIES={'CD_'+b:c for c,l in {
 'A':'002x 018v 018y 022y 023y 025y 028y 035y 036r 036y 038y 040 043 050y 053y 095 108 109 114 115 124 133 138 143 144 348a 359b 369b 025s w95 050s 035s 023s 053s 002s 038s',
 'B':'002 003 012 017y 019 023 034y 037y 042 042q 042r 042y 045y 046y 052 053 090 099y 107 120 126 163 354a 355b 394a 395b 427b w42 v07 w02 w52 034s 046s',
 'C':'024 w24','D':'022x','E':'004 x04 w04 u04'}.items() for b in l.split()}
_H,_M,_L=.05859375,.046875,.029296875   # how far the armour's back lies above the plain horse decides the raise of the hip colliders
RAISE={'CD_290':_H,'CD_291':_H,'CD_276':_M,'CD_283':_M,'CD_288':_M,'CD_293':_M,'CD_292':_M,'CD_285':_M,'CD_289':_M,'CD_282':_M,'CD_298':_L,'CD_279':_L}
