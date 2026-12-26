"""Rider outfits that keep the hips of the normal outfit: the belt, buckles, cages, chains and the cloth down to the height H stay as they are, on their own bones, and only
what hangs below goes; the trousers of ride.py come out from under it. python3 peplum.py OUT_DIR CD_...    KEEP {outfit: options} below.

H     the height where the cloth ends (bind pose; the crotch is at .84)
whole pieces whose lowest point is less than this below H stay whole
gone  {shape: pieces} that go wholly; stay {shape: pieces} that stay wholly
hem   (width, picture of the texture): a border along the cut edge"""
from scipy.spatial.distance import cdist
import sys,os
from ride import *
from recipes import R,LEGS,WIDE,steps
import recipes
KEEP={
'CD_005':dict(hem=(.02,(.57,.39,.78,.42))),'CD_010':dict(hem=(.008,(.8628,.1714,.8774,.186))),'CD_010x':dict(hem=(.03,(.05,.95,.68,.985))),
'CD_020y':dict(hem=(.012,(.7427,.1128,.7573,.1274))),'CD_025':dict(hem=(.01,(.9419,.8218,.9565,.8364))),
'CD_031y':dict(hem=(.007,(.814,.8892,.8286,.9038))),'CD_035y':dict(hem=(.022,(.5532,.6802,.5679,.6948))),
'CD_046':dict(whole=.03),'CD_047':dict(whole=.03),'CD_051y':dict(whole=.0,H=.93),'CD_050':dict(stay={'Dress':[4,5]},hem=(.03,(.2,.122,.72,.158))),'CD_050y':dict(stay={'Dress':[5,6]},hem=(.03,(.02,.945,.76,.972))),'CD_052':dict(hem=(.014,(.7651,.9067,.7798,.9214))),
'CD_052y':dict(hem=(.012,(.6948,.3853,.7095,.3999))),'CD_087':dict(hem=(.01,(.9399,.3276,.9546,.3423))),'CD_090y':dict(hem=(.04,(.01,.006,.375,.064))),'CD_091':dict(hem=(.012,(.8413,.0396,.856,.0542))),
'CD_091y':dict(hem=(.018,(.3,.06,.95,.075))),'CD_100':dict(hem=(.012,(.6079,.605,.6226,.6196))),'CD_113':dict(hem=(.012,(.9009,.9028,.9155,.9175))),'CD_119':dict(hem=(.012,(.3999,.4888,.4146,.5034))),
'CD_x04':dict(hem=(.012,(.0396,.1763,.0542,.1909))),'CD_x06':dict(hem=(.012,(.9487,.022,.9575,.0308)))}
for m_ in '005x 020y 025 025y 031 042 090y 101 113'.split():KEEP.setdefault('CD_'+m_,{})['legs']=False   # the skirt's own pattern on the legs, not the plain one made to lie under bands
KEEP['CD_035y']['chain']=False
KEEP['CD_030']=dict(paint=[(0,[(0,0),(180,0),(180,1),(0,1)],(.09,.37,.27,.66))])
KEEP['CD_x04']=dict(paint=[(0,[(0,0),(180,0),(180,1),(0,1)],(.1167,.4517,.1255,.4604)),(0,[(0,0),(90,0),(90,.52),(0,.52)],(.018,.192,.15,.297)),(0,[(90,0),(180,0),(180,.52),(90,.52)],(.018,.192,.15,.297))])
KEEP['CD_028']=dict(pick={})
KEEP['CD_042y']=dict(paint=[(0,[(0,0),(180,0),(180,1),(0,1)],(.225,.63,.285,.735)),(0,[(18,0),(72,0),(62,1),(28,1)],(.095,.41,.205,.74))])
for m_ in '050y 052y'.split():KEEP['CD_'+m_].pop('hem')   # crushed on the pleats
KEEP['CD_038y']=dict(own=True,only={'Dress':[13,14]})
KEEP['CD_089']=dict(own=True,only={})
KEEP['CD_047y']=dict(own=True,only={'Dress':[1]})
KEEP['CD_035']=dict(own=True,only={'Dress':[4,27]})
KEEP['CD_035y']=dict(own=True,only={'Dress':[8]},H=.72)
KEEP['CD_087'].update(own=True,only={'Dress':[0,1]})
KEEP['CD_042'].update(own=True,H=.74)
KEEP['CD_053y']=dict(own=True,H=.72)
KEEP['CD_002x']=dict(H=.84)
KEEP['CD_020y'].update(stay={'Dress':[3,10],'Keep':[2,3]})
KEEP['CD_024']=dict(gone={'Dress':[6,10]})
KEEP['CD_119']['gone']={'Dress':[18,19]}
KEEP['CD_049']=dict(H=.84)
KEEP['CD_024']['H']=.83
KEEP['CD_050y']['front']=0.
KEEP['CD_047']=dict(own=True,H=.74)
KEEP['CD_019y']=dict(own=True)
_p=lambda m,*i:[R[m][1]['skin']['paint'][j] for j in i]
KEEP['CD_101']['paint']=_p('CD_101',0,1,4,5,6,7)
KEEP['CD_113']['paint']=_p('CD_113',0,13,14,15)
KEEP['CD_024y']=dict(paint=_p('CD_024y',0,15,16,17,18,19,20))
KEEP['CD_002']=dict(paint=[_p('CD_002',0)[0],(1,[(45,.16),(60,.23),(60,.62),(45,.70),(30,.62),(30,.23)],(.934,.4,.992,.67))])
KEEP['CD_051']=dict(own=True,whole=.03,H=.76)
KEEP['CD_x04']['H']=.84
KEEP['CD_031']=dict(own=True)
KEEP['CD_033y']=dict(gone={'Dress':[20,21,96,97]})
KEEP['CD_048y']=dict(gone={'Dress':[11,12,21,22,52,53,69,84]})
for m_ in '005x 010x 024y 025 030 031y 033y 046 052 093 094 095 x06 002x'.split():KEEP['CD_'+m_]=dict(own=True)   # these have whole legwear, boots and guards of their own under the skirt
KEEP['CD_025']['H']=.70
KEEP['CD_031y']['gone']={'Dress':[36]}
KEEP['CD_x07']={**KEEP.get('CD_x07',{}),'gone':{'Dress':[34,35,108,109,121,122]}}
KEEP['CD_025y']['gone']={'Dress':[90,91]}
KEEP['CD_048y']['gone']['Dress']+=[3,41,42,70,83]
KEEP['CD_007']={**KEEP.get('CD_007',{}),'chain':False}
KEEP['CD_037']=dict(gone={'Dress':[5,20]})
KEEP['CD_049']=dict(H=.90,front=0.)
KEEP['CD_050y'].update(H=.86,front=.05)
KEEP['CD_101']['H']=.86
KEEP['CD_052y']['gone']={'Dress':[1]}
KEEP['CD_035y']['H']=.655
KEEP['CD_050'].pop('hem');KEEP['CD_010'].pop('hem')
KEEP['CD_087']['H']=.84
KEEP['CD_101']['front']=.12
KEEP['CD_042']['H']=.78
KEEP['CD_047y']['H']=.70
KEEP['CD_002']['H']=.76
KEEP['CD_005']['H']=.77
KEEP['CD_006']={**KEEP.get('CD_006',{}),'blot':{'Dress':(.004,.775,.056,.946,.84)}}
KEEP['CD_024']['gone']['Dress'].append(11)
KEEP['CD_007']['gone']={'Dress':[65,67,68,92,93,99,100,101,102,104,106,108,113,114,115,116,117,137]}
KEEP['CD_005x'].update(band={'Dress':{9:(.06,0),10:(.06,0),13:(.06,0)}})
KEEP['CD_035y'].update(H=.665,band={'Dress':{8:(.12,0)}})
KEEP['CD_046'].update(band={'Dress':{1:(.10,0),3:(.10,0),24:(.10,0),27:(.10,0)}})
KEEP['CD_046y']=dict(own=True,band={'Acc':{7:(.10,0),9:(.10,0)}})
KEEP['CD_047y'].update(H=.79,band={'Dress':{1:(.12,0)}})
KEEP['CD_095'].update(band={'Dress':{0:(.08,0),10:(.08,0),16:(.08,0),17:(.08,0),38:(.08,0)}})
KEEP['CD_033y'].update(band={'Dress':{0:(.14,0)}})
KEEP['CD_042'].update(band={'Dress':{4:(.10,0)}})
# the hem's own border kept on all the cloth that is cut
def _k(m,**kw):
    k=KEEP.setdefault('CD_'+m,{})
    for a,b in kw.items():
        if a=='gone':g=k.setdefault('gone',{});[g.__setitem__(s,sorted(set(g.get(s,[]))|set(v))) for s,v in b.items()]
        else:k[a]=b
for m_ in '010x 053y x06 048y x04 037 051y 049 006'.split():_k(m_,auto=.08,hem=None)
_k('101',gone={'Dress':[2,3,4,20,25,30]})
_k('113',gone={'Keep':[1]},paint=_p('CD_113',0,13))
_k('050',gone={'Dress':[3,21]})
_k('024y',gone={'Dress':[10,11],'Keep':[0]})
_k('024',gone={'DressA':[0]})
_k('025',gone={'Gradation':[0,1]},H=.62)
KEEP['CD_041']=dict(own=True,only={})
_k('093',stay={'Dress':[2]})
_k('002x',front=0.)
_k('007',paint=_p('CD_007',0))
_k('020',paint=_p('CD_020',0,1))
_k('025y',legs=False,paint=_p('CD_025y',0,1,2))
_k('048y',paint=[(0,[(0,0),(180,0),(180,1),(0,1)],(.40,.457,.42,.477)),*_p('CD_048y',1,5)])
_k('032',paint=[(0,[(0,0),(180,0),(180,1),(0,1)],(.49,.036,.51,.056)),*_p('CD_032',0)])
_k('x06',stay={'Dress':[1]},gone={'Keep':[0]})
KEEP['CD_006'].pop('auto');KEEP['CD_006']['band']={'Dress':{0:(.08,0)}}
_k('100',band={'Dress':{1:(.02,.84)}})
_k('x07',own=True)
_k('010',gone={'Dress':[87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,138,139,140,177,178,179,180,181,182,183,184,185,186,187,188,189,190,191,192,193,194,195,196,197,198,199,200,201,202,203,204,205,206,207,208,209,210,211,212,213,214,215,216,217,218,219,220,221,222,223,224,225,226,227,228]})   # the long bead chains
_k('052',flatuv={'Dress':{4:.46}})
_k('004',ride={'flare':([0,.75],[.015,0]),'wide':0.})   # room for the scabbard
_k('002',paint=_p('CD_002',0))
_k('107',gone={'Dress':[8,9]})
for m_ in '046 046y 095 037 051y 049 010x 005x 048y 047y'.split():[KEEP['CD_'+m_].pop(x_,0) for x_ in('band','auto')]   # moved up, the border tore at the slits in front: a clean edge, or a strip with the border's own picture
_k('010x',hem=(.03,(.05,.95,.68,.985)))
_k('048y',hem=(.035,(.14,.004,.9,.032)))
_k('005x',hem=(.02,(.011,.51,.028,.526)))
_k('050',front=-.05)
_k('007',gone={'Dress':[5]},hem=(.012,(.0581,.4702,.0728,.4849)))
_k('100',gone={'Gradation':[0,1]})   # a shade round the shins, seen now under the shorter hem
_k('004',swing={'PartsA':([2,4,5],7.,1.0,22.)})
KEEP['CD_101']['gone']['Dress']=[20,25,30];_k('101',band={'Dress':{2:(.01,.92),3:(.01,.92),4:(.01,.92)}})
KEEP['CD_107'].pop('gone')
_k('024',front=0.)
_k('107',top={'Dress':{8:.34,9:.34}})
KEEP['CD_101']['gone']['Dress'].append(4)
_k('047y',H=.62,front=0.,band={'Dress':{1:(.12,0)}})
_k('005x',H=.62,front=0.,band={'Dress':{9:(.06,0),10:(.06,0),13:(.06,0)}},hem=None)
_k('048y',H=.86,hem=None)
_k('049',H=.87,front=0.)
_k('095',H=.71,front=0.)
_k('010x',front=0.)
_k('050',H=.86,front=0.)
_k('024',H=.79)
_k('007',top={'Gradation':{0:-.93}})
_k('047y',H=.55)
_k('048y',H=.79)
_k('049',H=.92)
_k('095',H=.62,band={'Dress':{i_:(.08,0) for i_ in(0,10,16,17,38)}})
_l=list(LEGS['CD_050'] if 'CD_050' in LEGS else R['CD_050'][1]['skin']['paint']);_l[3]=(0,[(27,0),(63,0),(63,.72),(45,.82),(27,.72)],_l[3][2]);_l[4]=(0,[(43.5,.4),(46.5,.4),(46.5,.70),(43.5,.70)],_l[4][2])
_k('050',H=.88,paint=_l[:7]+_l[9:])   # the white panel ends in a point below the skirt
_k('048y',band={'Dress':{0:(.005,.93)}});KEEP['CD_048y']['paint'][2]=(0,[(45,.06),(64,.15),(64,.70),(45,.80),(26,.70),(26,.15)],KEEP['CD_048y']['paint'][2][2])   # the red panel ends in a point below the sash
_k('049',H=.96)
for m_ in '032 090y 107 136'.split():_k(m_,own=True)   # whole legs of their own under the skirt (owner, 2026-12-25: "Did you change leg shape for some of them like Fabio?")
_k('090y',hem=None,front=0.,H=.2)   # the skirt ends at the knee: every shorter hem looked cut, and the whole one does not go into the mount more than they did
_k('020',least=.7)   # no thigh of its own; not thinner than the leg
# the outfits that are not barred from the mounted classes (owner, 2026-12-25: "audit the non restricted units on riding and flying mounts"): only those whose cloth goes into a mount
for m_ in '003 018 018y 026y 028y 033 043 044 044y 054y 086 097y 104 106 108 109 117 120 126 133 135 142 164'.split():_k(m_,own=True)
_q=lambda *b:(0,[(0,0),(180,0),(180,1),(0,1)],b)   # one picture all round the leg
_k('102',paint=[_q(.30,.62,.68,.92)],boots=('CD_103','Dress',(7,8,13,14),(.30,.62,.68,.92)))
_k('103',gone={'Gradation':[0,1]},paint=[_q(.33,.76,.44,.83),(0,[(0,.86),(180,.86),(180,1),(0,1)],(.05,.245,.5,.31))])
_k('106x',own=True)
_k('113w',paint=[_q(.05,.24,.35,.44)])
_k('129',paint=[_q(.32,.15,.40,.50),(0,[(62,0),(118,0),(118,1),(62,1)],(.27,.12,.44,.60))])
_k('003',H=.66)
_k('054y',chain=False)
_k('142',gone={'Keep':[0]},stay={'Dress':[4]})
_k('131',paint=[_q(.785,.42,.84,.68)])
_k('309b',paint=[_q(.15,.36,.55,.42)])
_k('102',gone={'Dress':[7]})
_k('120',back=.12)
_k('126',back=.16)
for m_ in '018 026y 028y 086 106x 129 131 141 135 309b 028 030 032 035 035y 041 042y 046 051y 094 091 091y 119 087 031 031y 025 005 020'.split():KEEP.setdefault('CD_'+m_,{}).setdefault('back',.08)   # the wyvern's saddle has a high rear edge
_k('030',front=.16);_k('042',front=.16)
_k('047',swing={'PartsA':([0,1,2,4,6,7],0.,1.05,50.)});_k('047y',swing={'PartsA':([0,1,2,4,6,7],0.,1.05,50.)})
_k('106',swing={'Dress':([12,14,15],0.,1.0,50.)})
_k('049y',move={'PartsA':(None,(0,.05,-.09))})
_k('094',move={'PartsA':(None,(0,.06,-.07))})
_k('051y',move={'Dress':([6],(0,.07,-.02))})
_k('x06',move={'Add':(None,(0,.06,-.05))})
_k('136',move={'Dress':([11,33,39,55,116],(0,.06,-.05))})
# also: hanging pieces that the choice of pieces leaves out
_k('054y',gone={'Dress':[30,31]})
_k('030',also={'Dress':[19,23]},gone={'Dress':list(range(83,101))})
_k('046',also={'Dress':[21,25]})
_k('135',also={'Dress':[4]})
_k('032',also={'Dress':[2,3]},front=.12)
_k('102',blot={'Dress':(.85,.04,1.,.52,.95)})
_k('047',move={'PartsA':(None,(0,.12,-.05))});_k('047y',move={'PartsA':(None,(0,.12,-.05))})
_k('094',move={'PartsA':(None,(0,.13,-.08))})
_k('106',move={'Dress':([12,14,15],(0,.08,-.04))})
# long capes that part over the horse's rump with every cloth setting: shorter, with their own hem
_k('024',also={'PartsA':[0]},band={**KEEP['CD_024'].get('band',{}),'PartsA':{0:(.10,.78)}})
_k('004',also={'Dress':[0]},band={**KEEP['CD_004'].get('band',{}),'Dress':{0:(.0,.74)}})
_k('x04',also={'Dress':[0]},band={**KEEP['CD_x04'].get('band',{}),'Dress':{0:(.10,.74)}})
_k('012',own=True,only={'Dress':[2]},H=.80,band={'Dress':{2:(.0,.80)}})
_k('046',also={},gone={'Dress':[21,25]})   # the orange panel hung over the saddle's edge; cut shorter only a scrap was left
_k('051',H=.80,force={'Dress':[3]},also={'Dress':[3]},band={'Dress':{3:(.04,.88)}})   # the coat's tails went through every saddle
_k('054',back=.08,force={'Dress':[0,1]},also={'Dress':[0,1]},band={'Dress':{0:(.08,.785),1:(.05,.79)}})
_k('113',force={'Dress':[1]},also={'Dress':[1]},band={'Dress':{1:(.04,.87)}})
_k('113w',force={'Dress':[2]},also={'Dress':[2]},band={'Dress':{2:(.04,.87)}})
# second round of critics: these capes still folded or let the back through on the Great Knight horse or the elephant
_k('022x',own=True,only={'Mant':[0]},H=.76,band={'Mant':{0:(.09,.76)}})
_k('115',own=True,only={'Dress':[1]},H=.78,band={'Dress':{1:(.0,.78)}})
_k('143',own=True,only={'Dress':[0]},H=.80,band={'Dress':{0:(.10,.80)}})
_k('145',also={'Dress':[1]},band={'Dress':{1:(.12,.78)}})
_k('095',also={'PartsA':[0,1,4,5]},force={'PartsA':[0,1,4,5]},band={**KEEP['CD_095']['band'],'PartsA':{0:(.0,.80),1:(.0,.82),4:(.0,.82),5:(.0,.82)}})
_k('120',also={'Mant':[0]},force={'Mant':[0]},band={'Mant':{0:(.14,.84)}})
_k('004',band={'Dress':{0:(.0,.82)}});_k('x04',band={'Dress':{0:(.0,.82)}});_k('024',band={**KEEP['CD_024']['band'],'PartsA':{0:(.10,.84)}})
_k('131',least=.75);_k('129',least=.75)
_k('051',band={'Dress':{3:(.04,.91)}},back=.05)
_k('106x',own=False,also={'Dress':[0]},force={'Dress':[0]},band={'Dress':{0:(.0,.80)}})
_k('047',move={'PartsA':(None,(0,.22,-.07))});_k('047y',move={'PartsA':(None,(0,.22,-.07))});_k('094',move={'PartsA':(None,(.12,.02,.16))})   # at the left hip
_k('106',move={'Dress':([12,14,15],(0,.18,-.07))});_k('049y',move={'PartsA':(None,(0,.13,-.12))});_k('x06',move={'Add':(None,(0,.13,-.08))})
# third round
_k('120',band={'Mant':{0:(.0,.80)}});_k('004',H=.84,auto=.08,hem=None);_k('106x',front=.10);_k('049y',move={'PartsA':(None,(0,.19,-.12))})
_k('095',band={**KEEP['CD_095']['band'],'PartsA':{0:(.0,.86),1:(.0,.88),4:(.0,.88),5:(.0,.88)}})
_k('106',swing={'Dress':([8,12,14,15,19,74],0.,1.,50.)},move={'Dress':([8,12,14,15,19,74],(0,.12,-.07))})   # scabbard and sword together
# what still touched (owner, 2026-12-25: "Fix what still touches?"): swords, ornaments and loose ends
_k('047',swing={},move={'PartsA':(None,(.10,.21,.12))});_k('047y',swing={},move={'PartsA':(None,(.10,.21,.12))})   # the dagger at the left hip
_k('106',swing={},move={'Dress':([8,12,14,15,19,74],(.12,.19,.11))},bind={'Dress':([8,12,14,15,19,74],'Jnt_C_Hip')})
_k('119',move={'PartsA':(None,(.08,.17,.09))},bind={'PartsA':(None,'Jnt_C_Hip')})
_k('136',move={'Dress':([11,33,39,55,116],(.235,.17,.15))},bind={'Dress':([11,33,39,55,116],'Jnt_C_Hip')})
_k('012',short={'Dress':[([1],1,.98,.5),([12],1,.88,.5)]});_k('041',short={'Dress':[([4,5],1,.92,.55)]});_k('049',short={'Dress':[([27,28],1,.94,.45)]})
_k('095',short={'Dress':[([10,38],1,.95,.3),([16,55],1,.95,.6)]});_k('028',short={'Dress':[([9],2,-.175,0)]});_k('031y',short={'Dress':[([11],1,.88,.6)]})
_k('042y',gone={'Dress':[91,92,93,94,95,97,98,100,101,102,103,105,106,139,166,181]});_k('043',gone={'Dress':[62,64,65,66,67,68,81,82,83]},move={'Dress':([63],(0,.03,.012))});_k('108',bind={'Far':([0],'Jnt_C_Hip')},short={'Far':[([0],1,.98,.62)]},move={'Far':([0],(0,.05,.09))})
_k('136',short={'Dress':[([0,1,3,5,7],2,-.16,.55)]});_k('043',short={'Dress':[([0,1,6],2,-.15,.6)]})   # the fur's back lies before the high rear edge of the Great Knight's saddle
_k('012',H=.92,band={'Dress':{2:(.0,.92)}})   # on the Ornius the short cape hung round the seat's back like a loop
_k('133',only={'Dress':[2]},also={'Dress':[2]},force={'Dress':[2]},H=.74,band={'Dress':{2:(.22,.74)}})
_k('006',gone={'Dress':KEEP['CD_006'].get('gone',{}).get('Dress',[])+[33,34,38,41,46,47,68,69,85,88]})   # clasps of the front cloth
_k('007',gone={'Dress':KEEP['CD_007'].get('gone',{}).get('Dress',[])+[36]});_k('051y',gone={**KEEP.get('CD_051y',{}).get('gone',{}),'Dress':KEEP.get('CD_051y',{}).get('gone',{}).get('Dress',[])+[79,111]})
_k('012',capes={'Dress':{1:1.12}})
_k('090y',gone={'Dress':[19,20]})   # half pads on the thighs, cut through by the new shorts
_k('119',rigid={'PartsA':[0,1,2,3,4,5]})   # the sword swung on its own joint, away from the belt
_k('097y',gone={**KEEP.get('CD_097y',{}).get('gone',{}),'Acc':[13,14,19,20,21,26,27,28,38,40,45,46,49,50,51,52,53]},paint=[_q(.066,.9748,.0688,.9774)])
OLD=()   # built by recipes.py once; all go through here now
for m_ in '034 034y 049y'.split():_k(m_,own=True,only={})
_k('101',gone={'PartsA':[0]})   # the shawl over both arms trailed through every saddle
_k('006',capes={'Dress':{6:.95}},band={},even=.4)
for m_ in '024 145'.split():_k(m_,capehem=.10)
# cut above the saddles, these showed that there is nothing under their skirts: riding trousers down to their own legwear
_k('x06',own=False,ride=dict(hem=.6))
for m_ in '002x 003 005x'.split():_k(m_,own=False)
# 2026-12-26: what floated or touched the saddle once the skirt was gone
_k('106',gone={'Dress':[81, 83, 84, 86, 95, 96, 99, 102, 103, 107, 108, 114, 115, 122, 123, 129, 130, 135, 138, 141, 142, 148, 149, 152, 154, 156]})   # scales of the skirt that hung lower than it, or behind the hip
_k('133',gone={'Dress':[40,41,*range(63,136),*range(148,153)]})   # the bead belt lay on the skirt and stood in the air without it
_k('119',gone={'PartsA':[0,1,2,3,4,5]},rigid={})   # the sword at the back stood in the saddle
_k('054',gone={'Dress':[1,34,28]})   # the ruffles under the skirt
_k('051y',gone={'Dress':[80,112,119,136,137]})
# scarves and ribbons in front end above the neck of the mount
_k('028y',capes={'Dress':{73:1.20}});_k('117',capes={'Dress':{3:1.26}});_k('133',capes={'Dress':{23:1.28}});_k('038y',capes={'Dress':{13:1.05}});_k('097y',capes={'Dress':{0:1.09}})
_k('089',gone={'Dress':[20,31]});_k('035y',gone={'Dress':[48,52,63,68,75,87]},lay={'Dress':[46,54,70,73,89]})
_k('018',gone={'Dress':[36]});_k('095',band={**{a:b for a,b in KEEP['CD_095']['band'].items() if a!='Dress'},'Dress':{}})
_k('041',gone={'Dress':[7,*range(51,61),62,63]})   # the petals and the lower skirt: what was left of them stuck out
_k('126',gone={'Dress':[7, 14, 15, 16, 17, 18, 19, 20, 21, 22, 28, 30, 31, 32, 33, 34, 35, 36, 37]},paint=[_q(.06,.80,.20,.875)])   # the brushes and straps of the bag that hung on the robe
_k('109',gone={'Dress':[3,19,21,23]})
_k('044',paint=[_q(.61,.71,.69,.785)])   # the navy of its leotard: its hip cloth has the color of skin
_k('043',paint=[_q(.74,.56,.80,.62)])   # the navy of its tabard, for the same reason
# what the critics found in the pictures (2026-12-26): a loose strap, a hilt without its dagger, beads and torn cloth over the seat; flaps that stood off the thighs (floor: the cloth ends at the hip there)
_k('004',gone={'Dress':[15]});_k('107',gone={'Dress':[31,101]});_k('002x',gone={'Dress':[78,81]},waisttop=1.0);_k('053y',gone={'Dress':[12]});_k('115',capes={'Dress':{4:1.06}})
for _m,_f in {'141':.96,'309b':.91,'113':.90,'113w':.90,'028y':.90,'051y':.90,'106x':.92,'047y':.92,'003':.90,'037':.92,'026y':.98,'087':.96}.items():_k(_m,floor=_f)
_k('141',paint=[_q(.13,.14,.29,.27)]);_k('309b',paint=[_q(.40,.12,.52,.19)])   # plain cloth: the pictures ran into the tunic and a trim
_k('004',paint=[_q(.055,.73,.35,.96)]);_k('141',hip=.004)
_k('035y',gone={'Dress':[54,70]});_k('005x',gone={'Dress':[9,10,13]},waisttop=1.08);_k('024y',floor=.98);_k('026y',gone={'Dress':[4,6]});_k('131',gone={'Dress':[1]});_k('109',floor=.99);_k('091',gone={'Dress':[19]})   # scraps of cut cloth
_k('145',gone={'Dress':[2]});_k('087',flatuv={'Dress':{5:.60,6:.60}});_k('047',flatuv={'Dress':{5:.58}});_k('003',paint=[_q(.515,.31,.565,.41)])
_k('047',flatuv={});_k('087',paint=[_q(.05,.69,.25,.715)])
_k('051y',floor=1.0)
_k('047y',floor=1.0);_k('115',gone={'Dress':[3]})
_k('101',under=-.02)
# second round of critics
for m_ in '087 091 091y 141 309b'.split():_k(m_,back=0.)
for m_,f_ in (('113',1.),('087',1.),('091',1.01),('141',1.),('309b',1.),('006',1.),('100',1.),('052',1.),('046',1.),('054y',.98),('010',.98),('091y',.98),('108',.98),('106',.98),('120',.98)):_k(m_,floor=f_)
for m_ in '044y 022x 042 005x 050'.split():_k(m_,under=-.02)
_k('018',gone={'Dress':[28,29,30]});_k('x06',gone={'Dress':[37]});_k('094',gone={'Dress':[70]});_k('035y',gone={'Dress':[8]});_k('026y',gone={'Dress':[17]});_k('044',gone={'Dress':[22]},capes={'Dress':{11:1.06}});_k('044y',gone={'Dress':[46]});_k('018y',gone={'Dress':[49]});_k('031',waisttop=1.);_k('002x',waisttop=.97)
_k('100',gone={'Dress':[44,45,60,61,74,75]});_k('106',gone={'Dress':[116,121]});_k('018',gone={'Dress':[24]});_k('046',floor=1.04);_k('087',floor=1.04);_k('035y',gone={'Dress':[13]},floor=1.)
_k('087',floor=1.);_k('018y',gone={'Dress':[20]})
_k('018y',gone={'Dress':[27,41,42,43,48,*range(50,57),58,60]});_k('026y',gone={'Dress':[43,44]})
# third round of critics
_k('022x',gone={'Dress':[41,55]});_k('054y',gone={'Dress':[36]});_k('100',gone={'Dress':[52]});_k('309b',floor=1.04);_k('x04',gone={'PartsA':[1]});_k('020',gone={'Dress':[11]});_k('101',gone={'Dress':[19,40,41]})
_k('046',gone={'Dress':[1,3]});_k('026y',gone={'Dress':[29,56]});_k('028y',gone={'Dress':[4,5]});_k('030',gone={'Dress':[7]});_k('031',gone={'Dress':[2]});_k('035y',gone={'Dress':[46,89]});_k('038',floor=1.04);_k('044',gone={'Dress':[14,30]})
_k('106',gone={'Dress':[94,117,120]});_k('120',floor=1.02);_k('087',floor=1.02);_k('x07',floor=.96);_k('051y',floor=1.);_k('007',hem=None);_k('106',gone={'Dress':[111, 115, 116, 121, 122, 126]})
_k('106',purge={'Dress':[111,115,116,121,122,126]});_k('026y',purge={'Dress':[4,6,17,29,43,44,56]});_k('044',gone={'Dress':[2]});_k('087',floor=1.);_k('120',floor=1.08,back=0.);_k('087',capes={'Dress':{1:1.05}});_k('051y',paint=[_q(.309,.158,.371,.221)],capes={'Keep':{0:1.04}})
_k('010',purge={'Dress':[114,115,203]});_k('025',purge={'Gradation':[0,1]});_k('031',purge={'Dress':[2]});_k('035y',purge={'Dress':[8]},gone={'Dress':[73]});_k('044',purge={'Dress':[2]});_k('046',purge={'Dress':[1,3]});_k('054',purge={'Dress':[1,28,34]});_k('100',purge={'Gradation':[0,1],'Dress':[0]},gone={'Dress':[0,3]},hem=None);_k('103',purge={'Gradation':[0,1]});_k('106',purge={'Dress':[94,111,115,116,121,122,126]});_k('109',purge={'Dress':[3]},back=0.);_k('113',purge={'Keep':[1]})
_k('x04',capes={'Dress':{0:.94}},gone={'PartsA':[*range(12)]});_k('004',capes={'Dress':{0:.94}},gone={'PartsA':[*range(12)]})   # its sword: a part of the holder was left hanging in the air
_k('023y',gone={'Dress__Mat_Dress':[52, 53, 55, 57, 59, 61, 63, 65, 67, 68, 69, 82, 83, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 179, 181, 183, 186, 187, 189, 192, 193, 196, 197, 200, 202, 204, 216, 219, 221, 224, 225, 228, 229, 232, 234, 235, 238, 239, 241, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283]},purge={'Dress__Mat_Dress':[52, 53, 55, 57, 59, 61, 63, 65, 67, 68, 69, 82, 83, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 179, 181, 183, 186, 187, 189, 192, 193, 196, 197, 200, 202, 204, 216, 219, 221, 224, 225, 228, 229, 232, 234, 235, 238, 239, 241, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283]})   # strings of beads and diamonds that hung on the skirt, at the sides and behind
_k('019y',floor=.96)   # its seat and the hip above it opened behind on CD_283
_k('031y',gone={'Dress':[11]},purge={'Dress':[11]});_k('026y',back=0.,floor=1.03);_k('043',floor=1.);_k('003',floor=1.06,capes={'PartsA':{0:1.}})   # the first: a sash round both thighs went through the saddle of CD_283
_k('032',back=0.,floor=1.08);_k('018y',back=0.,floor=1.05,gone={'Dress':[20,27,41,42,43,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60]},purge={'Dress':[20,27,41,42,43,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60]})
_k('x07',gone={'Dress':[36]},purge={'Dress':[36]})
_k('006',capes={'Dress':{6:.87},'Mant':{0:.93}},onto={'Dress':([6,87,91],'Mant',.012)})   # the cloak was cut crooked and came through the purple strip on it
_k('120',gone={**KEEP['CD_120'].get('gone',{}),'PartsA':list(range(8))});_k('102',floor=.98);_k('007',gone={'Dress':KEEP['CD_007']['gone']['Dress']+[48,53,54,57,60,149]})   # a knife handle and its studs, a scrap of gold hem, single vine leaves: nothing held them any more
_k('002x',skindown=.945,under=.08,top={'Mat_Dress':{6:.95}})   # its bare back ended above the waist: a hole
_k('004',sleeves={'Dress':('__R[lr]','__M[thr]',1.12,.55,[0])});_k('x04',sleeves={'Dress':('__R[lr]','__M[thr]',1.12,.55,[0,1])})   # sleeves and cape are one piece: only the cape is cut
_k('143',capes={'Dress':{0:.86}})
for m_ in('048y','090y'):_k(m_,gone={'PartsB':[*range(28)]})
_k('048y',gone={'Dress':[59,61]})   # the frames on the hips, cut in half before
_k('030',own=False,paint=[_q(.8403,.831,.8433,.834)],gone={'Dress':[3]})   # its own short trousers and the new ones lay in each other
_k('042',hmax=.99,band={});_k('054',hmax=.85,band={},force={});_k('054y',hmax=.93,floor=.8)   # belt, bow and top ruffle stay whole
_k('018y',gone={'Dress':[2,5]},purge={'Dress':[2,5,*KEEP['CD_018y']['purge']['Dress']]})
_k('094',gone={'Dress':[47,48,51,53,54,57,59,62,63,*range(65,70),*range(74,79)]})   # the chain round the hips: its back links were gone and the ends hung in the air
_k('142',stay={'Dress':[4,9,10]});_k('049',gone={'Dress':[4,39,51,52]})   # the dagger whole; the half bag goes
_k('106x',gone={'Dress':[*range(28,39),40,42,61,63,*range(65,76)]})   # cut scales
_k('142',stay={'Dress':[4]},gone={'Dress':[9,10]});_k('106x',gone={'Dress':[39,64]});_k('050y',hmax=.98);_k('107',floor=.97,gone={'Dress':[5,26,27]})
_k('141',floor=1.03,front=0.,hip=.0);_k('018y',floor=1.);_k('113',hem=None,floor=.97);_k('135',skintop=.64)   # skin under its own trousers came through them
_k('012',capes={'Dress':{1:1.07}});_k('010x',gone={'Dress':[105]});_k('106',gone={'Dress':[90,97]})   # the frame on its back whole, with a short tail: cut level it hung in two halves
from legfit import skindown,fit
from attached import tidy
from legfit import lay,tuck
import wrap
from wraps import W as WRAPS
import json
CUTS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cuts.json')))
def _low(H):
    """a scarf or a cape that touches higher up has its own height: the tunic is not cut above the hip for it"""
    return [min(h,1.0 if abs(i*5+2.5-180)<100 else 1.02 if abs(i*5+2.5-180)<125 else 1.09) for i,h in enumerate(H)] if max(H)>1.11 else H
for c_ in CUTS.values():
    if c_.get('H'):c_['H']=_low(c_['H'])
HIPS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hips.json')))
def chains(P,pc,sm,gap=.012):
    """the group of each small piece sm: pieces nearer to each other than gap belong together"""
    from scipy.spatial import cKDTree
    if not len(sm):return np.zeros(0,int)
    v=np.flatnonzero(np.isin(pc,sm));ix=np.full(pc.max()+1,-1);ix[sm]=np.arange(len(sm));a=cKDTree(P[v]).query_pairs(gap,output_type='ndarray');i,j=ix[pc[v[a[:,0]]]],ix[pc[v[a[:,1]]]]
    return connected_components(sp.coo_matrix((np.ones(len(i)),(i,j)),shape=(len(sm),)*2))[1]
def height(P,front,back=0.,H=0,C=None):
    """heights, less in front of the middle: there the cloth lies over the saddle and ends higher, by front; back: the same behind, where a saddle's rear edge stands up;
    C: the heights of cuts.json by direction, for a cut at H: no cloth reaches below them"""
    a=np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2]));Y=P[:,1]-front*(1-smooth(a,15,50))-back*smooth(a,115,150)
    if not C:return Y
    C=np.array(C);f=(np.degrees(np.arctan2(P[:,0],P[:,2]))+180)/5-.5;i=np.floor(f).astype(int);u=f-i;return np.minimum(Y,P[:,1]-(C[i%72]*(1-u)+C[(i+1)%72]*u-H))
def border(e,n,c,hem,dry=False):
    """a strip in the picture hem[1], hem[0] wide, along the cut edge; c: the corners that were moved there"""
    q=e.sh[n];C=np.zeros(len(q['P0']),bool);C[c]=True;w,pic=hem;need={};x0,y0,x1,y1=pic;A=q.setdefault('add',{});nv=q.setdefault('newn',{});src=q.setdefault('newsrc',{})
    for l in range(min(4,len(e.S[n][2]))):
        f=e.faces(n,l);k=e.kept(n,l);nn=vnormals(q['P0'],f);f=f[k&q['hold'][f].all(1)];g=np.concatenate([f[:,:2],f[:,1:],f[:,[2,0]]]);_,ix=np.unique(q['P'].round(5),axis=0,return_inverse=True);ix=ix.ravel();s_=np.sort(ix[g],1)@[ix.max()+1,1];u,i,ct=np.unique(s_,return_index=True,return_counts=True);b=g[i[(ct==1)]];b=b[C[b].all(1)];nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
        ce=q['P'][b].mean(1);out=(nn[b].mean(1)[:,0]*ce[:,0]+nn[b].mean(1)[:,2]*ce[:,2])>0;b=b[out]
        if not len(b):continue
        L=e.S[n][2];end=L[l+1][2] if l+1<len(L) else e.S[n][1];us=np.zeros(e.S[n][1],bool);us[e.faces(n,l)[e.kept(n,l)]]=True;us[np.array(A.get(l,[]),int).reshape(-1)]=True;us[np.fromiter(nv,int,len(nv))]=True;fr=np.arange(L[l][2],end);fr=fr[~us[fr]];room=int((~e.kept(n,l)).sum())-len(A.get(l,[]))
        u=np.unique(b);nv2=2*len(np.unique(ix[u]));sides=2 if room>=4*len(b) else 1
        if dry:need[l]=(nv2,4*len(b));continue
        if len(fr)<nv2 or room<2*len(b):print(e.m,'level',l,'no room for the border',len(fr),nv2,room,2*len(b));continue
        nx={ix[a_]:i_ for i_,(a_,b_) in enumerate(b)};pv={ix[b_] for a_,b_ in b};seen=set();T={};asp=w*(x1-x0)/max(y1-y0,1e-6)   # metres for the whole picture; it runs to and fro along the edge
        for st in [i_ for i_,(a_,_) in enumerate(b) if ix[a_] not in pv]+list(range(len(b))):
            t=0.;sg=1
            while st is not None and st not in seen:
                seen.add(st);T.setdefault(ix[b[st,0]],t);d=np.linalg.norm(q['P'][b[st,1]]-q['P'][b[st,0]])/asp
                if not 0<=t+sg*d<=1:sg=-sg
                t=min(max(t+sg*d,0.),1.);T.setdefault(ix[b[st,1]],t);st=nx.get(ix[b[st,1]])
        dn={}
        for a_ in u:   # the cloth goes on in this direction
            d=q['P0'][a_]-q['P'][a_];d=d/max(np.linalg.norm(d),1e-6)+[0,-1.,0];dn.setdefault(ix[a_],[]).append((d/max(np.linalg.norm(d),1e-6),nn[a_],a_))
        F=[];at={}
        for i_,(k_,v) in enumerate(dn.items()):
            d=np.mean([x[0] for x in v],0);m_=np.mean([x[1] for x in v],0);m_=m_/max(np.linalg.norm(m_),1e-9);c_=v[0][2];at[k_]=(fr[2*i_],fr[2*i_+1],m_)
            for r_ in(0,1):
                x=fr[2*i_+r_];q['P'][x]=q['P'][c_]+m_*.004+d*(w*r_-.004*(1-r_));q['uv'][x]=(x0+(x1-x0)*T[k_],y0+(y1-y0)*r_);q['W'][x]=q['W'][c_];q['I'][x]=q['I'][c_];nv[int(x)]=m_;q.setdefault('trim',set()).add(int(x));src[int(x)]=int(c_)
        for a_,b_ in b:
            v0,v1,m_=at[ix[a_]];v2,v3,_=at[ix[b_]];f2=[(v0,v1,v3),(v0,v3,v2)];p_=q['P'][list(f2[1])]
            if np.cross(p_[1]-p_[0],p_[2]-p_[0])@m_<0:f2=[x[::-1] for x in f2]
            F+=f2+([x[::-1] for x in f2] if sides==2 else [])
        A[l]=[tuple(int(y) for y in x) for x in F]+list(A.get(l,[]));z=fr[:nv2];q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),z).astype(int);q['drop'][z]=9;q['done'][z]=True;q['hold'][z]=False
    return need
def shards(e,n,cut,part=.06):
    """scraps that a cut left of a piece, joined to nothing: they go. cut: the corners of the pieces that were cut"""
    q=e.sh[n];pc=e.pieces(n);P=q['P'];out=[]
    for l in range(len(e.S[n][2])):
        f=e.faces(n,l);f=f[q['hold'][f].all(1)&cut[f].all(1)]
        if not len(f):continue
        ar=np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1);f=f[ar>1e-9];ar=ar[ar>1e-9]
        if not len(f):continue
        u,ix=np.unique(P[f].reshape(-1,3).round(4),axis=0,return_inverse=True);g=ix.reshape(-1,3);k=len(u);c=connected_components(sp.coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),shape=(k,k)))[1][g[:,0]];A=np.bincount(c,ar);b=pc[f[:,0]];M=np.zeros(pc.max()+1);np.maximum.at(M,b,A[c]);y=P[f][:,:,1];hi=np.full(len(A),-9.);lo_=np.full(len(A),9.);np.maximum.at(hi,c,y.max(1));np.minimum.at(lo_,c,y.min(1));z=(A[c]<part*M[b])|((hi-lo_)[c]<.014);out.append(np.setdiff1d(f[z],f[~z]))
    out=np.concatenate(out) if out else np.zeros(0,int)
    if len(out):q['hold'][out]=False;e.hide(n,out)
    return len(out)
def clip(e,n,cut,H,Y):
    """the faces of the pieces cut that reach over the height H end there: their lower corners move up along the edge to it, with picture and weights"""
    q=e.sh[n];P=q['P0'];hold=q['hold'];low=cut&(Y<H);v2=[]
    for l in range(len(e.S[n][2])):
        f=e.faces(n,l);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];w=low[f];k=w.any(1)&~w.all(1)&cut[f].all(1);f,w=f[k],w[k];A=[];B_=[]
        for i in range(3):
            for j in range(3):
                m=w[:,i]&~w[:,j];A.append(f[m,i]);B_.append(f[m,j])
        a,b=np.concatenate(A),np.concatenate(B_)
        if not len(a):continue
        # the nearest corner above decides
        d=np.linalg.norm(P[a]-P[b],axis=1);s=np.abs(P[a]-P[b])[:,[0,2]].sum(1)+.2*d;o=np.lexsort((s,a));a,b=a[o],b[o];i=np.unique(a,return_index=True)[1];a,b=a[i],b[i];t=((H-Y[a])/np.maximum(Y[b]-Y[a],1e-6))[:,None]
        q['P'][a]=P[a]+(P[b]-P[a])*t;q['uv']=q['uv'].copy();q['uv'][a]=q['uv'][a]*(1-t)+q['uv'][b]*t;q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),a).astype(int);hold[a]=True;v2.append(a)
        nb=len(q['bone']);M=np.zeros((len(a),nb));np.add.at(M,(np.arange(len(a))[:,None],q['I'][a]),q['W'][a]*(1-t));np.add.at(M,(np.arange(len(a))[:,None],q['I'][b]),q['W'][b]*t);o=np.argsort(-M,1)[:,:4];W=np.take_along_axis(M,o,1);q['W'][a]=W/W.sum(1,keepdims=True);q['I'][a]=np.where(W>0,o,0)
    return np.concatenate(v2) if v2 else np.zeros(0,int)
def bandup(e,n,piece,H,b,Y,cut,ev=.7):
    """the lowest b of the cloth (its own border and hem) moves up to end at the height H, and only the cloth between goes. Returns the vertices kept. Position and weights come
    from the cloth that hung there before, at the same place round the hip."""
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter1d
    q=e.sh[n];P=q['P0'];nb=len(q['bone']);keep=np.zeros(len(P),bool);C=[]
    zc=.0;th=np.arctan2(P[:,0],P[:,2]-zc)
    for i in np.unique(piece[cut]):
        k=cut&(piece==i);v=np.flatnonzero(k);N=90;f=e.faces(n,0);f=f[k[f].all(1)];g_=np.array([(x_,y_,12-x_-y_) for x_ in range(13) for y_ in range(13-x_)])/12
        low_=f[Y[f].min(1)<np.percentile(Y[v],70)];sp=np.einsum('ij,fjk->fik',g_,P[low_]).reshape(-1,3);sy=np.einsum('ij,fj->fi',g_,Y[low_]).ravel();bn=((np.arctan2(sp[:,0],sp[:,2]-zc)+np.pi)/(2*np.pi)*N).astype(int)%N;lo=np.full(N,9.);np.minimum.at(lo,bn,sy);g=np.flatnonzero(lo<9)
        if not len(g):continue
        x=np.r_[g-N,g,g+N];lo=np.interp(np.arange(-N,2*N),x,np.tile(lo[g],3));lo=gaussian_filter1d(lo,ev);at=(th+np.pi)/(2*np.pi)*N-.5+N;L=np.interp(at,np.arange(3*N),lo);sh=np.maximum(H-L,0)
        sh=np.where(sh<.02,0,sh);top=k&(Y>=H+b);bot=k&(Y<=L+b)&(sh>0);mid=k&~top&~bot&(sh>0);still=k&(sh==0);Yn=np.where(bot,Y+sh,np.where(mid,H+b,Y))
        # the cloth to lie on
        S=[];f=e.faces(n,0);f=f[k[f].all(1)];cr=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);cn=P[f].mean(1);out=cr[:,0]*cn[:,0]+cr[:,2]*(cn[:,2]-zc)>0
        bc=np.array([(x_,y_,5-x_-y_) for x_ in range(6) for y_ in range(6-x_)])/5
        W=np.zeros((len(P),nb),np.float32);np.add.at(W,(np.repeat(v,4),q['I'][v].ravel()),q['W'][v].ravel())
        sgn=np.zeros(len(P));np.add.at(sgn,f.ravel(),np.repeat(np.where(out,1.,-1.),3))
        for l in range(1,len(e.S[n][2])):
            fl=e.faces(n,l);fl=fl[k[fl].all(1)];cl=np.cross(P[fl[:,1]]-P[fl[:,0]],P[fl[:,2]]-P[fl[:,0]]);cm=P[fl].mean(1);np.add.at(sgn,fl.ravel(),np.repeat(np.where(cl[:,0]*cm[:,0]+cl[:,2]*(cm[:,2]-zc)>0,1.,-1.),3))
        # corners of the faces across the two lines: their picture is taken where the line crosses the edge
        uv0=q['uv'].copy();done=np.zeros(len(P),bool);use=np.zeros(len(P),bool)
        for l in range(len(e.S[n][2])):
            fl=e.faces(n,l);fl=fl[k[fl].all(1)];ed=np.concatenate([fl[:,[0,1]],fl[:,[1,2]],fl[:,[2,0]]]);ed=np.concatenate([ed,ed[:,::-1]])
            for side,lev in((top,np.full(len(P),H+b)),(bot,L+b)):
                a=ed[mid[ed[:,0]]&side[ed[:,1]]]
                if not len(a):continue
                use[a[:,0]]=True;d=np.abs(th[a[:,0]]-th[a[:,1]]);o=np.lexsort((d,a[:,0]));a=a[o];a=a[np.unique(a[:,0],return_index=True)[1]];a=a[~done[a[:,0]]];t=np.clip((lev[a[:,0]]-Y[a[:,0]])/np.where(np.abs(Y[a[:,1]]-Y[a[:,0]])<1e-6,1,Y[a[:,1]]-Y[a[:,0]]),0,1)[:,None]
                q['uv'][a[:,0]]=uv0[a[:,0]]*(1-t)+uv0[a[:,1]]*t;done[a[:,0]]=True
        mv=np.flatnonzero(bot|mid&use)
        for s_ in(1,-1):
            fs=f[(out==(s_>0))&(Y[f].max(1)>H-.03)&(Y[f].min(1)<H+b+.08)];w=mv[(sgn[mv]>=0)==(s_>0)]
            if not len(fs):fs=f[(Y[f].max(1)>H-.03)&(Y[f].min(1)<H+b+.08)]
            if not len(w) or not len(fs):continue
            ip=np.repeat(fs,len(bc),0);bb=np.tile(bc,(len(fs),1));pp=(P[ip]*bb[:,:,None]).sum(1);yy=(Y[ip]*bb).sum(1);tt=np.arctan2(pp[:,0],pp[:,2]-zc)
            X=lambda t_,y_:np.c_[np.sin(t_)*.2,np.cos(t_)*.2,y_];tr=cKDTree(X(tt,yy));d,j=tr.query(X(th[w],Yn[w]),k=min(12,len(pp)));g=np.exp(-((d-d[:,:1])/.008)**2);g/=g.sum(1,keepdims=True)
            r=np.hypot(pp[:,0],pp[:,2]-zc);R=(r[j]*g).sum(1);dy=((pp[:,1]-yy)[j]*g).sum(1);q['P'][w]=np.c_[np.sin(th[w])*R,Yn[w]+dy,np.cos(th[w])*R+zc]
            M=np.zeros((len(w),nb));
            for c_ in range(j.shape[1]):
                for z_ in range(3):M+=W[ip[j[:,c_],z_]]*(bb[j[:,c_],z_]*g[:,c_])[:,None]
            o=np.argsort(-M,1)[:,:4];ww=np.take_along_axis(M,o,1);q['W'][w]=ww/ww.sum(1,keepdims=True);q['I'][w]=np.where(ww>0,o,0)
        keep|=top|still;keep[mv]=True;C.append(mv)
        low=np.flatnonzero(k&keep&(q['P'][:,1]<H-.02));q['P'][low,1]=H;C.append(low)   # at the side edges a narrow tip stayed below the new hem: it goes flat into it
        # faces of the middle only
        for l in range(len(e.S[n][2])):
            fl=e.faces(n,l);z=mid[fl].all(1)|(mid[fl].any(1)&~(mid|top)[fl].all(1)&~(mid|bot)[fl].all(1))&k[fl].all(1);e.lose(n,l,z)
    return keep,(np.concatenate(C) if C else np.zeros(0,int))
def covertop(e,out):
    """how high new trousers may reach: as long as cloth that stays (not the pieces out {shape: ids}) lies all round. When the rider leans forward the tunic rises behind, and one saw into it over the trousers"""
    k=9;g=(np.stack(np.meshgrid(*[np.arange(k)]*2),-1).reshape(-1,2)+1/3)/k;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];C=np.zeros((12,36),bool)
    for n,q in e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Gradation' in n:continue
        P=q['P0'];f=e.faces(n,0);f=f[~np.isin(e.pieces(n)[f[:,0]],out.get(n,[]))];f=f[(P[f][:,:,1].max(1)>.94)&(P[f][:,:,1].min(1)<1.2)&(e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb')[f]<.1).all(1)]
        if len(f):p=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);r=np.hypot(p[:,0],p[:,2]);i=((p[:,1]-.96)/.015).astype(int);z=(p[:,1]>=.96)&(i<12)&(r>.06)&(r<.26);C[i[z],(np.degrees(np.arctan2(p[z,0],p[z,2]))%360/10).astype(int)%36]=True
    C|=np.roll(C,1,1)&np.roll(C,-1,1);n=0
    while n<12 and C[n].all():n+=1
    return .96+.015*n-.01 if n else 0.
def wrapped(e,o):
    """options of an outfit whose own skirt is laid round the legs (wrap.py): 'wrap' {sel: {shape: pieces} or left out, what wrap.auto finds, plus: / but: more or fewer, and wrap.wrap's own};
    nothing of it is cut, and there are no new trousers; what cuts.json says for capes, sleeves and hanging things still counts"""
    w=dict(o['wrap']);e.oneside=w.pop('oneside',{});c=CUTS.get(e.m) or {};full=lambda x:next((n for n in e.sh if n[len(e.m)+1:]==x),x);ex=lambda x:{n:[i_ for a_,b_ in x.items() if n in e.named(a_) for i_ in b_] for n in e.sh}
    hold=ex(w.pop('leave',{}))
    nb_=w.pop('noboots',False)   # its robe reaches the ground: no boots made from the corners of its hem
    w.pop('rest',None);w.pop('push',None);w.pop('narrow',None);w.pop('slit',None);w.pop('dye',None);w.pop('stick',None);w.pop('even',None);w.pop('crush',None);w.pop('one',None);w.pop('clear',None);w.pop('side',None);w.pop('sash',None);w.pop('room',None);w.pop('deep',None);w.pop('flat',None);w.pop('allcape',None);w.pop('drop',None);w.pop('most',None);w.pop('under',None);w.pop('soft',None);w.pop('glue',None);w.pop('dome',None)   # settle.py, stiff.py
    e.still=ex(w.pop('still',{}));[hold[n].extend(v) for n,v in e.still.items()]   # stays as it is and does not even bend with the cloth under it: plates and chains round the hip
    for n,v in ex(w.pop('hard',{})).items():   # a sheath, a pouch, a plate: not cloth. It stays as it is, with the rings, studs and straps on it
        if not v:continue
        from scipy.spatial import cKDTree
        pc=e.pieces(n);P_=e.sh[n]['P0'];t_=cKDTree(P_[np.isin(pc,v)]);hold[n]=sorted({*hold[n],*v,*[int(i_) for i_ in np.unique(pc) if (lambda p:len(p)>3 and np.ptp(p,axis=0).max()<.2 and np.median(t_.query(p)[0])<.015)(P_[pc==i_])]});print(e.m,'hard',n,hold[n])
    go={full(n):[i_ for i_ in v if i_ not in hold[full(n)]] for n,v in c.get('gone',{}).items() if full(n) in e.sh}
    if 'slit' in WRAPS.get(e.m,{}) and WRAPS[e.m].get('room','panel' not in WRAPS[e.m]):go={n:v for n,v in go.items() if n[len(e.m)+1:].startswith('Parts')}   # the whole skirt keeps its flowers, tassels and beads; settle.slit() takes what hangs in the slit. A panel's new edge needs the room of a few small pieces (room: they are named in 'gone')
    for n,v in ex(w.pop('gone',{})).items():
        if v:go[n]=sorted({*go.get(n,[]),*v})
    for n,v in ex(w.pop('kept',{})).items():go[n]=[i_ for i_ in go.get(n,[]) if i_ not in v];hold[n]=[*hold[n],*v]   # cuts.json left it out; glue() in stiff.py puts it in its place
    bk_=w.pop('backs',True);own0_=ex(o['wrap'].get('gone',{}))
    for n,v in [x_ for x_ in go.items() if 'Parts' not in x_[0]] if bk_ else []:   # bows, pouches and flaps behind the hip had gone because of the saddle's back; now they sit in front of it (settle.py)
        q=e.sh[n];pc=e.pieces(n);x_=[]
        for i_ in v:
            k_=np.flatnonzero(pc==i_);p_=q['P0'][k_]
            if len(k_) and i_ not in own0_[n] and p_[:,1].min()>(.80 if np.ptp(p_,axis=0).max()>.07 else .74) and (.93 if np.ptp(p_,axis=0).max()>.07 else .77)<p_[:,1].max()<1.17 and p_[:,2].max()<.01 and e.on(n,'Hip|Skirt|Spine1|Ba_0|Sk_|Bp_|Cc_|Sa_|Ds_')[k_].mean()>.6 and (bk_ is True or i_ in ex(bk_).get(n,[])):x_.append(i_)
        if x_:go[n]=[i_ for i_ in v if i_ not in x_];hold[n]=[*hold[n],*x_];print(e.m,'behind the hip, back again',n,x_)
    hu_=w.pop('hung',True);sz_=lambda p:np.ptp(p,axis=0).max();own_=ex(o['wrap'].get('gone',{}));W_={}
    for n,v in [x_ for x_ in go.items() if 'Parts' not in x_[0]] if hu_ else []:   # ornaments and strips in front and at the sides: wrap.hung puts them on the cloth they belong to
        q=e.sh[n];pc=e.pieces(n);x_=[]
        for i_ in v:
            p_=q['P0'][np.flatnonzero(pc==i_)]
            if len(p_) and i_ not in own_[n] and sz_(p_)<.27 and p_[:,1].min()>.40 and p_[:,1].max()<1.12 and abs(np.degrees(np.arctan2(abs(p_[:,0].mean()),p_[:,2].mean())))<100 and (hu_ is True or i_ in ex(hu_).get(n,[])):x_.append(i_)
        if x_:go[n]=[i_ for i_ in go[n] if i_ not in x_];hold[n]=[*hold[n],*x_];W_[n]=x_
    if W_:w['back_']=W_
    sel,go,cp=wrap.auto(e,go)
    if 'sel' in w:sel=ex(w.pop('sel'))
    for n,v in ex(w.pop('plus',{})).items():sel[n]=sorted({*sel.get(n,[]),*v})
    for n,v in ex(w.pop('but',{})).items():sel[n]=[i_ for i_ in sel.get(n,[]) if i_ not in v]
    for n,v in [(n_,list(v_)) for n_,v_ in go.items() if 'Parts' not in n_ and v_]:   # the one on the left was taken off and its twin on the right stayed: it comes back, the way its twin is
        pc=e.pieces(n);P_=e.sh[n]['P0'][:len(pc)];C_={int(i_):(P_[pc==i_].mean(0),np.ptp(P_[pc==i_],axis=0)) for i_ in np.unique(pc)};x_=[]
        for i_ in v:
            if i_ in own0_[n] or i_ not in C_ or abs(C_[i_][0][0])<.03:continue
            t_=[j_ for j_,(c_,z_) in C_.items() if j_!=i_ and np.abs(c_*[-1,1,1]-C_[i_][0]).max()<.012 and np.abs(z_-C_[i_][1]).max()<.01]
            if not t_ or set(t_)&set(v):continue
            x_.append(i_)
            if t_[0] in sel.get(n,[]):sel[n]=sorted({*sel[n],i_})
            else:hold[n]=[*hold[n],i_]
            if t_[0] in W_.get(n,[]):W_[n]=[*W_[n],i_]
        if x_:go[n]=[i_ for i_ in go[n] if i_ not in x_];print(e.m,'its twin stayed, back again',n,x_)
    ap_=w.pop('apron',True);nap_=ex(w.pop('noapron',{}));fr_=w['front']={k_:dict(v_) for k_,v_ in w.get('front',{}).items()};had_={n:{j_ for a_,b_ in fr_.items() if n in e.named(a_) for i_ in b_ for j_ in (i_ if isinstance(i_,tuple) else (i_,))} for n in e.sh}
    for n,q in e.sh.items() if ap_ else []:   # a narrow panel down the middle of the front stays in one piece: a short apron over the lap that keeps its trim (wrap.py, front), with what is sewn on it
        pc=e.pieces(n);L_={i_:q['P0'][np.flatnonzero(pc==i_)] for i_ in np.unique(pc)}
        ok_=lambda p:p[:,0].min()<-.015 and p[:,0].max()>.015 and abs(p[:,0].min()+p[:,0].max())<.05 and np.abs(p[:,0]).max()<.17 and p[:,2].min()>0 and p[:,1].max()>.85 and sz_(p)>.15;low_=.90 if any(ok_(L_[i_]) and L_[i_][:,1].min()<.79 for i_ in sel.get(n,[]) if i_ not in nap_[n]) else .79   # what lies on such a panel goes forward with it
        for i_ in [x_ for x_ in sel.get(n,[]) if x_ not in nap_[n]]:
            p_=L_[i_];a_,b_=p_.min(0),p_.max(0)
            if i_ in had_[n] or not(ok_(p_) and a_[1]<low_) or ap_ is not True and i_ not in ex(ap_).get(n,[]):continue
            from scipy.spatial import cKDTree
            t_=cKDTree(p_);g_=[int(i_)]
            for j_,x_ in L_.items():
                if j_!=i_ and j_ not in had_[n] and j_ not in go.get(n,[]) and len(x_) and sz_(x_)<.15 and x_[:,1].max()<1.10 and x_[:,1].min()<.99 and (x_[:,:2].mean(0)>a_[:2]-.01).all() and (x_[:,:2].mean(0)<b_[:2]+.01).all() and np.median(t_.query(x_)[0])<.04:g_.append(int(j_))
            fr_.setdefault(n[len(e.m)+1:],{})[tuple(g_)]=(max(.78,float(a_[1])),.05,1.02 if b_[1]>.95 else float(b_[1]),.07);sel[n]=[j_ for j_ in sel[n] if j_ not in g_];had_[n]|=set(g_);print(e.m,'an apron',n,g_,a_.round(2),b_.round(2))
            if n in W_:W_[n]=[j_ for j_ in W_[n] if j_ not in g_]
    capes={full(n):{int(i_):h_ for i_,h_ in v.items()} for n,v in c.get('cape',{}).items() if full(n) in e.sh and 'Body' not in n};cx=w.pop('capes',{})
    for n in e.sh:capes.setdefault(n,{}).update({i_:h_ for a_,b_ in cx.items() if n in e.named(a_) for i_,h_ in b_.items()})
    for n,v in cp.items():[capes[n].setdefault(i_,.93) for i_ in v]
    capes={n:{i_:h_ for i_,h_ in v.items() if i_ not in hold[n]} for n,v in capes.items()}
    f2_={n:{i_:h_ for a_,b_ in w.get('front2',{}).items() if n in e.named(a_) for i_,h_ in b_.items()} for n in e.sh};w.pop('front2',0)
    for n,v in f2_.items():go[n]=[i_ for i_ in go.get(n,[]) if i_ not in v]
    keepcape=ex(w.pop('cutcape',{}));fit_={n:{i_:h_ for i_,h_ in v.items() if 'Body' not in n and i_ not in keepcape[n] and i_ not in go.get(n,[])} for n,v in capes.items()};capes={n:{i_:h_ for i_,h_ in v.items() if i_ not in fit_[n]} for n,v in capes.items()}   # capes keep their hem: capeshort.py
    full_=w.pop('whole',True)
    if full_:   # the cape stays as long as it is, with what hangs on it: the cape setting (native12/mount_capes.py) lays it over the mount
        from scipy.spatial import cKDTree
        c_={n:[i_ for i_ in v if full_ is True or i_ in ex(full_).get(n,[])] for n,v in fit_.items()};X_=[e.sh[n]['P0'][np.isin(e.pieces(n),v)[:len(e.sh[n]['P0'])]] for n,v in c_.items() if v]
        if X_:
            t_=cKDTree(np.concatenate(X_))
            for n,v in go.items():
                pc=e.pieces(n);b_=[i_ for i_ in v if i_ not in own_[n] and (lambda p:len(p) and (lambda d_:np.median(d_)<.09 and d_.min()<.02)(t_.query(p)[0]) and sz_(p)<.35 and p[:,1].min()<1.0)(e.sh[n]['P0'][np.flatnonzero(pc==i_)])]
                if b_:go[n]=[i_ for i_ in v if i_ not in b_];hold[n]=[*hold[n],*b_]
                if b_ and n in W_:W_[n]=[i_ for i_ in W_[n] if i_ not in b_]
            for n,v in c_.items():hold[n]=[*hold[n],*v];fit_[n]={i_:h_ for i_,h_ in fit_[n].items() if i_ not in v}
        print(e.m,'cape stays whole',{n[len(e.m)+1:]:v for n,v in c_.items() if v})
    for n,v in f2_.items():fit_.setdefault(n,{}).update(v)   # {piece: (height it ends at, height it is pressed together from)}: panels in front, longer than the lap
    tail={full(n):[int(i_) for i_ in v] for n,v in c.get('tail',{}).items()};tk_=ex(w.pop('cuttail',{}));[hold[n].extend(i_ for i_ in v if i_ not in tk_[n]) for n,v in tail.items() if n in hold]   # sleeves, ribbons and half capes keep their length too, unless cuttail names them
    as_=w.pop('asis',eval(os.environ.get('ASIS') or 'False'));as_=dict(as_) if as_ else as_
    if as_ is not False:   # a short skirt that ends above the saddle and spreads with the thighs already: as it is; what is behind the hip sits in front of the saddle's back (settle.py), and in front it makes room for the pommel (wrap.arched)
        for n in go:   # what went because it hung in the way of a skirt laid round the legs is back, but for the weapons at the hip
            if n[len(e.m)+1:len(e.m)+6]!='Parts' or (as_ or {}).get('arms'):b_=[i_ for i_ in go[n] if i_ not in own0_.get(n,[])];go[n]=[i_ for i_ in go[n] if i_ not in b_];hold[n].extend(b_);b_ and print(e.m,'nothing in the way, back again',n,b_)
        from scipy.spatial import cKDTree
        as_ and as_.pop('arms',0)
        ids_={n:[int(i_) for i_ in v] for n,v in sel.items() if v}
        for n,v in W_.items():ids_.setdefault(n,[]).extend(v)
        cl_={n:sorted(set(v)) for n,v in ids_.items()}
        for n,v in ids_.items():
            pc=e.pieces(n);P_=e.sh[n]['P0'];t_=cKDTree(P_[np.isin(pc,v)[:len(P_)]]);ids_[n]=sorted({*v,*[int(i_) for i_ in np.unique(pc) if i_ not in go.get(n,[]) and (lambda p:len(p)>3 and np.ptp(p,axis=0).max()<.5 and p[:,1].max()<1.05 and p[:,1].min()>.45 and np.median(t_.query(p)[0])<.03)(P_[np.flatnonzero(pc==i_)]) and e.on(n,'Leg1$|Leg2|Knee')[np.flatnonzero(pc==i_)].mean()<.5]})
        [hold[n].extend(v) for n,v in sel.items()]
        if (as_ or {}).get('front'):   # its panel in the middle is shortened on its own (wrap.fronts), the rest rises
            for a_,b_ in w.get('front',{}).items():
                fr_={int(i_) for t_ in b_ for i_ in (t_ if isinstance(t_,tuple) else (t_,))}
                for n in e.named(a_):ids_[n]=[i_ for i_ in ids_.get(n,[]) if i_ not in fr_];cl_[n]=[i_ for i_ in cl_.get(n,[]) if i_ not in fr_]
        else:w['front']={}
        for a_,b_ in (as_ or {}).get('lift',{}).items():[ids_.setdefault(n,[]).extend(b_) for n in e.named(a_)]
        if as_ is not None and as_.pop('arch',True):
            w['arch']=[]
            for x_ in [as_,*as_.pop('more',[])]:   # only: just these rise
                x_=dict(x_);o_={n:v for n,v in ex(x_.pop('only',{})).items() if v};x_.pop('front',0);w['arch'].append(dict(ids=o_ or ids_,cloth=o_ or cl_,**x_))
    lo_=w.pop('keepabove',.74)   # hip flaps, tassets and short upper layers that end above this height keep their own shape: only what is longer has to go round the legs
    if lo_ and as_ is False:
        for n,v in sel.items():
            P_=e.sh[n]['P0'];y_={i_:P_[np.flatnonzero(e.pieces(n)[:len(P_)]==i_)] for i_ in v};b_=[i_ for i_,p_ in y_.items() if p_[:,1].min()>lo_ and p_[:,1].max()>.96 and np.ptp(p_,axis=0).max()>.09]   # hangs from the waist; what is sewn on longer cloth goes with that
            big={i_:p_ for i_,p_ in y_.items() if np.ptp(p_,axis=0).max()>.15}
            if big and b_:b_+=[i_ for i_,p_ in y_.items() if i_ not in b_ and i_ not in big and p_[:,1].min()>lo_-.06 and min(big,key=lambda j_:np.median(cdist(p_,big[j_]).min(1))) in b_]   # a button on a flap stays with it
            hold[n].extend(b_);b_ and print(e.m,'short, stays as it is',n,b_)
    sel={n:[i_ for i_ in v if i_ not in go.get(n,[]) and i_ not in capes.get(n,{}) and i_ not in fit_.get(n,{}) and i_ not in hold[n]] for n,v in sel.items()};sel={n:v for n,v in sel.items() if v}
    stay={n:[int(i_) for i_ in np.unique(e.pieces(n)) if i_ not in go.get(n,[]) and i_ not in capes.get(n,{}) and i_ not in tail.get(n,[]) or i_ in sel.get(n,[]) or i_ in hold[n] or i_ in fit_.get(n,{})] for n in e.sh}   # everything else stays whole
    r=dict(H=.79,whole=.2,front=.05,own=True,nohips=True,free=stay,stay=stay,tuck=False,chain=False,gone={n:v for n,v in go.items() if v},capes={n:v for n,v in capes.items() if v},short={n:v for n,v in fit_.items() if v})
    r.update({k:w.pop(k) for k in list(w) if k in('capehem','top','band','sleeves','onto','ontop','skintop','flatuv','even','pic','slide','cut','panel')});r.update({k:o[k] for k in('boots','sleeves','capehem','onto') if k in o and k not in r and not(k=='boots' and nb_)});r['wrap']={**w,'sel':sel}
    print(e.m,'wraps',{n[len(e.m)+1:]:v for n,v in sel.items()},'gone',{n[len(e.m)+1:]:v for n,v in go.items() if v},'capes',{n[len(e.m)+1:]:v for n,v in capes.items() if v});return r
def build(m,out,**o):
    p,r,before,after=(list(R.get(m,()))+[None]*4)[:4];e=Edit(m);o={**dict(H=.79,whole=.2,front=.05),**KEEP.get(m,{}),**o};o.setdefault('wrap',WRAPS.get(m,{}));o=wrapped(e,o) if o['wrap'] is not None else {k_:v for k_,v in o.items() if k_!='wrap'};H=o['H'];cc=CUTS.get(m) or {};cc={**cc,'H':[max(h_,o['floor']) for h_ in cc['H']]} if 'floor' in o and cc.get('H') else cc;cc={**cc,'H':[min(h_,o['hmax']) for h_ in cc['H']]} if 'hmax' in o and cc.get('H') else cc;fr_=lambda n:[x for a_,b_ in o.get('free',{}).items() if n in e.named(a_) for x in b_]
    of=lambda d,n:(lambda r_:{i_:h_ for i_,h_ in r_.items() if int(i_) not in fr_(n)} if isinstance(r_,dict) else [i_ for i_ in r_ if i_ not in fr_(n)])((cc.get(d) or {}).get(n[len(m)+1:],[]));s=pick(e,**(o.get('pick',p) or {}))
    out_={n:list(of('gone',n))+[int(i_) for i_ in dict(of('cape',n) or {})]+[x for a,b in o.get('gone',{}).items() if n in e.named(a) for x in b]+[x for a,b in o.get('capes',{}).items() if n in e.named(a) for x in b] for n in e.sh};utop_=round(max(0.,min(max(cc.get('H') or [0]),1.08)+.03-.97,min(o.get('waisttop',1.10),covertop(e,out_))-.97),3);utop_=min(utop_,round(o.get('waisttop',2)-.97,3))
    if os.environ.get('SAYTOP'):print(m,'top',utop_+.97,'cloth to',round(covertop(e,out_),3),'H',max(cc.get('H') or [0]))
    r=dict(r or {});k=r.pop('skin',{});r.pop('keep',0);r.pop('waist',0);[r.pop(x,0) for x in('cuts','put','plain')]
    if m in LEGS and o.get('legs',True):k={**{a:b for a,b in (k or {}).items() if a in('blur',)},'paint':LEGS[m]}
    if 'paint' in o:k={'paint':o['paint']}
    k=dict(k or {});src=k.pop('src',None);r.update(plain=(.965,0),utop=utop_,fit=8,gusset=0);r.setdefault('taper',.06);own=o.get('own',False) or 'skin' in ((list(R.get(m,()))+[None]*2)[1] or {}) and R[m][1]['skin'] is None   # with its own trousers under the skirt: no new ones
    if own and m in HIPS and not o.get('nohips'):   # but nothing of them under the hip: short ones, down to its own legwear
        own=False;e.nocov=True;h_,pic=HIPS[m];r={**{'hem':h_,'knee':.07},**{x:y for x,y in r.items() if x in('crotch','flat','zc')}} if h_ else r;k=k if 'paint' in o or k.get('paint') and (h_ or 0)<.62 else {'paint':[_q(*pic)]} if pic else {};r.update(plain=(.965,0),utop=utop_,fit=8,gusset=0);r.setdefault('taper',.06)
        if h_:r['hem']=h_;r['shin']=h_+.03   # the legs below them stay
        t_={n:np.flatnonzero(np.isin(e.pieces(n),of('cut',n))&(e.sh[n]['P0'][:,1]<.97)) for n in e.sh if of('cut',n)};s={n:np.union1d(s.get(n,np.zeros(0,int)),t_.get(n,np.zeros(0,int))).astype(int) for n in {**s,**t_}};s={n:v for n,v in s.items() if len(v)}
    if not own:e.skin=r['sk']=Skin(e,src(e,s) if src else s,**{'top':.97,**k})
    st={};spare=np.zeros((5,2),int)
    for n in e.sh:   # what stays
        if n not in s and not any(n in e.named(a) for a in {**o.get('only',{}),**o.get('also',{}),**o.get('capes',{})}) and not any(of(x_,n) for x_ in('cut','gone','cape','tail')):continue
        q=e.sh[n];s.setdefault(n,np.zeros(0,int));pc=e.lodpieces(n);P=q['P0'];Y=height(P,o['front'],o.get('back',0.),H,cc.get('H'));
        tl={int(i_):h_ for i_,h_ in dict(of('tail',n) or {}).items()}
        if tl:   # sleeves, ribbons and half capes: by their length from where they are held
            from autocut import reach
            for i_,h_ in tl.items():v_=np.flatnonzero(e.pieces(n)==i_);Y[v_]=H+h_-reach(e,n,v_)
        lo=np.full(pc.max()+1,9.);hi=-lo;np.minimum.at(lo,pc,Y);np.maximum.at(hi,pc,Y);big=e.pieces(n)
        mn=np.full((pc.max()+1,3),9.);mx=-mn;np.minimum.at(mn,pc,P);np.maximum.at(mx,pc,P);ext=(mx-mn).max(1);whole=(hi>H)&(lo>H-np.where(ext>.3,min(.08,o['whole']),o['whole']));w=whole[pc];on=np.isin(big,[x for a,b in o['only'].items() if n in e.named(a) for x in b]) if 'only' in o else None;pk=np.bincount(big,np.isin(np.arange(len(P)),s[n]),minlength=big.max()+1)>0;pk[[i_ for a_,b_ in o.get('also',{}).items() if n in e.named(a_) for i_ in b_]+of('cut',n)+list(tl)+[int(i_) for i_ in dict(of('cape',n) or {})]]=True;w|=~pk[big] if on is None else ~on;w|=np.isin(big,[x for a,b in o.get('stay',{}).items() if n in e.named(a) for x in b]);w&=~np.isin(big,of('cut',n)+list(tl));cape={int(i_):h_ for i_,h_ in dict(of('cape',n) or {}).items()};cape.update({i_:h_ for a_,x_ in o.get('capes',{}).items() if n in e.named(a_) for i_,h_ in x_.items()});w&=~np.isin(big,list(cape));g=np.isin(big,of('gone',n))|np.isin(big,[x for a,b in o.get('gone',{}).items() if n in e.named(a) for x in b]);w&=~g
        for a_,bx in o.get('blot',{}).items():   # a dark lining: faces with their picture in this box go
            if n in e.named(a_):
                uv_=q['uv'].reshape(len(P),-1)[:,:2];in_=(uv_>=bx[:2]).all(1)&(uv_<=bx[2:4]).all(1)&(P[:,1]<bx[4]);e.hide(n,np.flatnonzero(in_));g|=in_;w&=~in_
        for a_,x_ in o.get('force',{}).items():   # cut although they end above H: the heights in band
            if n in e.named(a_):w&=~np.isin(big,x_)
        # beads and studs: those that hang together in a chain go or stay together; a stud on the cloth that goes, goes with it
        sm=np.flatnonzero((ext<(.07 if o.get('chain',True) else .13))&(ext>0)&(np.bincount(pc,pk[big] if on is None else on,minlength=pc.max()+1)>0));cl=chains(P,pc,sm) if o.get('chain',True) else np.arange(len(sm))
        for c in np.unique(cl):
            k_=sm[cl==c];keep_=hi[k_].max()>H+.03 and lo[k_].min()>H-(.32 if o.get('chain',True) else -.005)
            w[np.isin(pc,k_)&~g]=keep_
            if not keep_:w[np.isin(pc,k_[lo[k_]>H-.005])&~g]=True
        cut=~w&~g&((hi[pc]>H)|np.isin(big,list(cape)))&~np.isin(pc,sm);q['hold']=w|cut&(Y>=H);L4=np.arange(len(P))>=(e.S[n][2][4][2] if len(e.S[n][2])>4 else len(P));q['hold'][L4&~w&(Y<H+.07)]=False   # far away there is little room, and the trousers come first
        bands_=[];bd=o.get('band',{});bk=np.zeros(len(P),bool)
        if 'auto' in o:bd={**bd,n[len(m)+1:].split('__')[0].strip('_'):{int(i_):(o['auto'],0) for i_ in np.unique(big[cut]) if (cut&(big==i_)).sum()>150 and pk[i_] and Y[big==i_].min()<H-.06 and not any(i_ in x_ for a_,x_ in bd.items() if n in e.named(a_))}}
        for a_,x_ in bd.items():
            if n in e.named(a_):
                for i_,(b_,h_) in x_.items():
                    if i_ in cape:continue
                    kk_=cut&(big==i_);kp,mv=bandup(e,n,pc,h_ or H,b_,Y,kk_,o.get('even',.7));bk|=kk_;q['hold'][kk_]=kp[kk_];bands_.append(mv)
        slv=np.zeros(len(P),bool)
        for a_,(r_,c_,*_) in o.get('sleeves',{}).items():   # sleeves in one piece with the cape (joints r_, the cape's own c_) stay whole: cut level with it they were torn sheets
            if n in e.named(a_):slv|=(e.on(n,r_)>e.on(n,c_))&np.isin(big,list(cape));cut&=~slv;q['hold'][slv]=True
        for i_,h_ in cape.items():   # capes: level, with their own hem
            b_,h0=next((x_[i_] for a_,x_ in bd.items() if n in e.named(a_) and i_ in x_),(.08,0));b_=o.get('capehem',0.);kk_=~g&(big==i_)&~slv   # plain: with its own hem moved up most of them crumpled
            if kk_.any():kp,mv=bandup(e,n,pc,max(h_,h0 or 0),b_,P[:,1],kk_,o.get('even',.7));bk|=kk_;q['hold'][kk_]=kp[kk_];bands_.append(mv);cut|=kk_
        z=np.setdiff1d(np.flatnonzero((cut|g|np.isin(pc,sm)&~w)&~q['hold']),s[n])
        if 'wrap' in o:   # beads, scales and studs on cloth that is laid round the legs or hangs as an apron stay (they went as if the cloth under them had been cut); wrap.hung puts them on it
            fr_g={j_ for a_,x_ in o['wrap'].get('front',{}).items() if n in e.named(a_) for i_ in x_ for j_ in (i_ if isinstance(i_,tuple) else (i_,))};sv_=[int(i_) for i_ in np.unique(big[~q['hold']]) if i_ in o['stay'].get(n,[]) and i_ not in o['gone'].get(n,[]) and i_ not in o['wrap']['sel'].get(n,[]) and i_ not in o['wrap'].get('back_',{}).get(n,[]) and (~q['hold'][big==i_]).any() and np.median(ext[pc[big==i_]])<.13]
            if sv_:k_=np.isin(big,sv_);q['hold'][k_]=True;z=z[~k_[z]];cut&=~k_;b_=[i_ for i_ in sv_ if i_ not in fr_g];o['wrap'].setdefault('back_',{}).setdefault(n,[]).extend(b_);print(m,'small pieces that stay',n[len(m)+1:],sv_)
        if len(z):e.hide(n,z)   # what hangs on other bones goes as well
        st[n]=dict(P=q['P0'].copy(),W=q['W'].copy(),I=q['I'].copy(),uv=q['uv'].copy());c=clip(e,n,cut&~bk,H,Y);c=np.concatenate([c]+bands_).astype(int);sh_=shards(e,n,cut,o.get('shard',.06));st[n].update(P=q['P'].copy(),W=q['W'].copy(),I=q['I'].copy(),uv=q['uv'].copy(),c=c)
        if o.get('hem') and len(c):
            for l,x in border(e,n,c,o['hem'],True).items():spare[l]=np.maximum(spare[l],x)
        q['P']=q['P0'].copy();q['uv']=q['uv'].copy()
    s={k_:v for k_,v in s.items() if len(v)}
    if own:
        for n in st:e.hide(n,np.flatnonzero(~e.sh[n]['hold']))
    else:
        ys=min(np.percentile(e.sh[k_]['P0'][v,1],.5) for k_,v in s.items());r.setdefault('hem',max(ys,.17) if ys<.45 else max(ys,.62))
        if ys>=.45:r.setdefault('flat',([.55,.80],[.70,.76]))
        r.update(WIDE.get(m,{}));r.setdefault('shin',.44);r.update(o.get('ride',{}));e.spare=[tuple(int(y) for y in x) for x in spare] if spare.any() else None;ride(e,s,**r)
    for n,x in st.items():
        q=e.sh[n];q['hold'][np.fromiter(q.get('newn',{}),int)]=False;h=np.flatnonzero(q['hold']);x['c']=np.intersect1d(x['c'],h)   # corners no face used went to the trousers
        for a in('P','W','I','uv'):q[a][h]=x[a][h]
        q['drop'][h]=0;q['done'][h]=False;q['done'][x['c']]=True;q['uvs']=np.union1d(np.setdiff1d(q.get('uvs',np.zeros(0,int)),h),x['c']).astype(int)
        if o.get('hem') and len(x['c']):border(e,n,x['c'],o['hem'])
    for a_,x_ in o.get('top',{}).items():   # boot tops that come through the trousers end at this height
        for n in e.named(a_):
            for i_,y0 in x_.items():e.hide(n,np.flatnonzero((e.pieces(n)[:len(e.sh[n]['P0'])]==i_)&(e.sh[n]['P0'][:,1]*np.sign(y0)>y0)))   # below 0: what is under -y0 goes
    for a_,x_ in o.get('flatuv',{}).items():   # the shade under the skirt is painted on the trousers: above this height they take their picture from there
        for n in e.sh:
            if n in e.named(a_):
                q=e.sh[n];pc=e.pieces(n);y=q['P0'][:,1]
                for i_,y0 in x_.items():
                    k=np.flatnonzero((pc[:len(y)]==i_))
                    if isinstance(y0,tuple):   # (from, to, where): the shade of scales painted on the cloth, that has moved under them: between these heights the cloth takes its picture from below, straight down
                        from scipy.spatial import cKDTree
                        lo_,hi_,at_=y0;X_=q['P0'][k];N_=vnormals(q['P0'],np.concatenate([e.faces(n,l) for l in range(len(e.S[n][2]))]))[k];g_=np.c_[X_[:,0],X_[:,2],.2*N_/np.maximum(np.linalg.norm(N_,axis=1,keepdims=True),1e-9)];b_=np.abs(y[k]-at_)<.035;
                        import tview;T_=tview.rider(e.m).tex;uv_=q['uv'][k]%1;c_=T_[(uv_[:,1]*T_.shape[0]).astype(int),(uv_[:,0]*T_.shape[1]).astype(int)].astype(float);b_&=np.abs(c_-np.median(c_[b_],0)).sum(1)<70   # not from a lining
                        j_=(y[k]>lo_)&(y[k]<hi_)
                        j=k[j_];q['uv']=q['uv'].copy();q['uv'][j]=q['uv'][k[b_][cKDTree(g_[b_]).query(g_[j_])[1]]];q['done'][j]=True;q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),j).astype(int);continue
                    if y0<0:j=k[y[k]>-y0];q['done'][j]=True;q['uv']=q['uv'].copy();q['uv'][j]=q['uv'][k[np.abs(y[k]+y0+.06).argmin()]];q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),j).astype(int);continue   # one color
                    a=k[np.abs(y[k]-y0)<.03];q['uv']=q['uv'].copy();j=k[y[k]>y0];q['uv'][j,1]=np.median(q['uv'][a,1]);q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),j).astype(int)
    if 'hip' in o:e.hip=o['hip']
    if 'loose' in o:e.loose=o['loose']   # a skirt that became trousers: wider than the leg, legfit.loose
    if 'under' in o:e.under=o['under']   # the skin goes up to this far below the top of new trousers
    if not own:fit(e,s)
    if o.get('tuck',True):tuck(e,min(utop_+.97,1.10))
    if 'skindown' in o:skindown(e,o['skindown'])
    if o.get('short'):
        import capeshort
        for n,x_ in o['short'].items():
            fr__=next((np.clip(e.on(n,y_[0])/np.maximum(e.on(n,y_[0])+e.on(n,y_[1]),1e-6),0,1) for a_,y_ in o.get('sleeves',{}).items() if n in e.named(a_)),None)
            for i_,h_ in x_.items():capeshort.short(e,n,i_,*(h_ if isinstance(h_,tuple) else (h_,)),free=None if WRAPS.get(m,{}).get('allcape') else fr__,drop=WRAPS.get(m,{}).get('drop',0.),flat=WRAPS.get(m,{}).get('flat',1.))
        capeshort.weights(e)
    if 'wrap' in o:wrap.wrap(e,**o['wrap'])
    if o.get('slide'):wrap.slides(e,o['slide'])
    if o.get('panel'):wrap.panels(e,o['panel'])
    if o.get('cut'):wrap.cuts(e,o['cut'])
    if o.get('pic'):wrap.pics(e,o['pic'])
    if o.get('ontop'):[ontop(e,n,*x_) for a_,x_ in o['ontop'].items() for n in e.named(a_)]
    if 'skintop' in o:   # the skin of the legs above this height goes: trousers lie over it
        for n in e.sh:
            if 'Body' in n and 'hadow' not in n:P_=e.sh[n]['P0'];e.cover(n,np.flatnonzero((P_[:,1]>o['skintop'])&(P_[:,1]<.80)&(np.abs(P_[:,0])<.25)))
    for a_,x_ in o.get('lay',{}).items():   # what hung on the skirt lies on the trousers
        for n in e.named(a_):lay(e,n,[i_ for i_ in x_ if i_ not in out_[n]])   # not the space of pieces that are gone: the new trousers live there
    for a_,(ids,b_,gap_) in o.get('onto',{}).items():   # a strip that lies on a cape moves with the cape under it, gap_ behind it: on joints of its own the cape came through it
        for n in e.named(a_):onto(e,n,ids,e.named(b_)[0],gap_)
    for a_,x_ in o.get('rigid',{}).items():   # held by the hip, not by a swinging joint
        for n in e.named(a_):v=np.flatnonzero(np.isin(e.pieces(n),x_));e.weigh(n,v,{'Jnt_C_Hip':np.ones(len(v))})
    for a_,x_ in o.get('purge',{}).items():   # pieces that are gone whose own faces were still drawn, shaped to the trousers: diamonds on the seat
        for n in e.named(a_):
            big=e.pieces(n);nw=np.zeros(len(big),bool);nw[np.fromiter(e.sh[n].get('newn',{}),int)]=True
            for l in range(len(e.S[n][2])):f=e.faces(n,l);e.lose(n,l,np.isin(big,x_)[f].all(1)&~nw[f].any(1))
    for a_,x_ in o.get('sleeves',{}).items():   # below y0 the sleeves keep the share f_ of their length: whole they went into the horse's flank
        for n in e.named(a_) if len(x_)>2 else []:
            q=e.sh[n];pr=e.pieces(n);v=np.flatnonzero(np.isin(pr,x_[4])&(q['P'][:len(pr),1]<x_[2])&~np.isin(np.arange(len(pr)),np.fromiter(q.get('newn',{}),int)));a1,b1=e.on(n,x_[0])[v],e.on(n,x_[1])[v]
            q['P'][v,1]=x_[2]+(q['P'][v,1]-x_[2])*(1-(1-x_[3])*a1/np.maximum(a1+b1,1e-6));q['done'][v]=True
    for n,q in e.sh.items():   # feet and legs that hang on the hip by a fifth (CD_113: never seen under its gown) stood off the trousers in the saddle
        if 'hadow' in n:continue
        L_=len(q['P0']);B=q['bone'][q['I'][:L_]].astype(str);h_=B=='Jnt_C_Hip';l_=(q['W'][:L_]*((np.char.find(B,'_Leg')>0)|(np.char.find(B,'_Foot')>0)|(np.char.find(B,'_Toe')>0))).sum(1);v=np.flatnonzero(('slit' not in WRAPS.get(m,{}))&(q['P0'][:,1]<.42)&(l_>.2)&((q['W'][:L_]*h_).sum(1)>.04))
        if len(v):w_=np.where(h_[v],0,q['W'][v]);q['W'][v]=w_/w_.sum(1,keepdims=True);q['done'][v]=True;print(m,'legs off the hip',n,len(v))
    for a_,x_ in getattr(e,'oneside',{}).items():   # a sash over the lap: nobody sees its back, and its place is needed
        for n in e.named(a_):
            pc=e.pieces(n);P_=e.sh[n]['P0']
            for l in range(len(e.S[n][2])):f=e.faces(n,l);e.sh[n].setdefault('one',{})[l]=np.isin(pc,x_)[f].all(1)&(np.cross(P_[f[:,1]]-P_[f[:,0]],P_[f[:,2]]-P_[f[:,0]])[:,2]<0)
    if 'boots' in o:e.boots(e.named('Dress')[0],*o['boots'])
    print(m,getattr(e,'lay',None));r_=finish(e,out);tidy(e,out,finish)
    if 'wrap' in o:import settle,order,shutil,stiff,smooth;os.environ.get('PRE') and shutil.copy(out,'%s/%s.zst'%(os.environ['PRE'],m));settle.settle(m,out);('asis' in WRAPS.get(m,{}) or smooth.smooth(m,out));stiff.stiff(m,out,skip=WRAPS.get(m,{}).get('soft',{}));stiff.glue(m,out,WRAPS.get(m,{}).get('glue'));order.order(m,out,skin='slit' in WRAPS.get(m,{}));__import__('sash').sash(m,out,WRAPS.get(m,{}).get('sash'));__import__('loose').drop(m,out) if 'slit' in WRAPS.get(m,{}) else None;settle.under(m,out)
    return r_
def ontop(e,n,ids,gap=.012,flap=.12,belt=9.,arm='Arm|Hand|Finger|Wrist|Elbow|Clavicle'):
    """a sash in front (pieces ids of shape n) moves with the skirt under it, gap in front of it: held by the hip alone, the skirt rose through it when the thighs did. Each row of it comes forward
    as far as its deepest point needs, so it stays flat; small ornaments move whole, with the cloth they hang on; at the belt it stays where it is; flap: so far below the belt it stays behind what lay over it; belt: what is above that height is not touched (a sash that goes on over the chest)"""
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter1d
    r=e.sh[n];pc=e.pieces(n);v=np.flatnonzero(np.isin(pc,ids)[:len(r['P0'])]&(r['P0'][:,2]>-.02)&(r['P'][:len(r['P0']),1]<belt+.02));v=np.setdiff1d(v,np.fromiter(r.get('newn',{}),int))
    if not len(v):print(e.m,'ontop: nothing there',n,ids);return
    X=r['P'][v].copy();top=np.percentile(X[:,1],98)
    g=np.stack(np.meshgrid(*[np.arange(5)]*2),-1).reshape(-1,2);g=(g+1/3)/5;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];S=[];F=[];G=[];N=[];B=[]
    for a in e.sh:
        if 'hadow' in a or 'Body' in a:continue
        q=e.sh[a];pa=e.pieces(a);f=e.faces(a,0);f=f[e.kept(a,0)];L=len(q['P0']);f=f[(f<L).all(1)];big=np.array([i for i in np.unique(pa) if np.ptp(q['P0'][np.flatnonzero(pa[:L]==i)],axis=0).max()>.2 and not(a==n and i in ids)] if len(pa) else [])
        P=q['P'];sm_=f[~np.isin(pa[f[:,0]],big)&~((a==n)&np.isin(pa[f[:,0]],ids))&(P[f][:,:,2].min(1)>0)&(e.on(a,arm)[f].max(1)<.2)];B.append(np.einsum('ij,fjk->fik',g,P[sm_]).reshape(-1,3));k=np.isin(pa[f[:,0]],big)&(P[f][:,:,2].min(1)>-.03)&(e.on(a,arm)[f].max(1)<.2)&(P[f][:,:,1].min(1)<1.02);f=f[k]
        if len(f):S.append(np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3));F.append(np.repeat(f,len(g),0));G.append(np.tile(g,(len(f),1)));N.append(np.full(len(f)*len(g),list(e.sh).index(a)))
    if not S:return
    S,F,G,N=map(np.concatenate,(S,F,G,N));O_=r['P0'][v];d_,j_=cKDTree(O_[:,:2]).query(S[:,:2]);z_=(d_>.03)|(S[:,2]<O_[j_,2]+.002);B=np.concatenate(B);dB,jB=cKDTree(O_[:,:2]).query(B[:,:2]);over=np.concatenate([S[~z_],B[(dB<.03)&(B[:,2]>O_[jB,2]+.002)]]);S,F,G,N=S[z_],F[z_],G[z_],N[z_]   # a buckle or a drape that lay over it stays over it
    t=cKDTree(S[:,:2]);nb=t.query_ball_point(X[:,:2],.014);k=np.array([c[np.argmax(S[c,2])] if len(c) else t.query(x[:2])[1] for c,x in zip(nb,X)])
    need=np.maximum(S[k,2]+gap*np.clip((top-X[:,1])/.15,.1,1)-X[:,2],0)*np.clip((top-.01-X[:,1])/.04,0,1);yy=np.arange(X[:,1].min(),X[:,1].max()+.01,.01);row=np.array([need[np.abs(X[:,1]-y)<.012].max(initial=0) for y in yy]);row=np.maximum(gaussian_filter1d(row,2),row*.9);d=np.interp(X[:,1],yy,row)
    if len(over):   # it stays behind that buckle
        nb=cKDTree(over[:,:2]).query_ball_point(X[:,:2],.012);cap=np.array([max(over[c,2].min()-(.002 if flap<.13 else .008)-x[2],-.008 if flap>.13 else 0) if len(c) and x[1]>top-flap else 9. for c,x in zip(nb,X)]);cr=np.array([cap[np.abs(X[:,1]-y)<.012].min(initial=9.) for y in yy]);d=np.minimum(d,np.interp(X[:,1],yy,cr))
    names=list(e.sh);w={}
    for j in range(3):
        for a in np.unique(N[k]):
            q=e.sh[names[a]];z=N[k]==a;I=np.array(q['bone'])[q['I'][F[k[z],j]]].astype(str);W_=q['W'][F[k[z],j]]*G[k[z],j][:,None]
            for b in np.unique(I):w.setdefault(b,np.zeros(len(v)));w[b][z]+=np.where(I==b,W_,0).sum(1)
    h=np.clip((top-.03-X[:,1])/.12,0,1);w={b:x*h for b,x in w.items()};w['Jnt_C_Hip']=w.get('Jnt_C_Hip',0)+1-h
    u=pc[v];low=cKDTree(np.c_[X[:,1]*1.,X[:,0]*.15])
    for b in w:w[b]=np.array([w[b][c].mean() for c in low.query_ball_point(np.c_[X[:,1],X[:,0]*.15],.02)])   # even over a row
    sz={i:np.ptp(X[u==i],axis=0).max() for i in np.unique(u)};B_=np.flatnonzero(np.array([sz[i]>=.10 for i in u]))
    for i in sz:
        z=u==i
        if sz[i]<.10:
            if len(B_):   # a bead, a tassel, one string of a fringe
                a,b_=cKDTree(X[B_]).query(X[z]);j=B_[b_[np.argmin(a)]]
                if a.min()<.02:
                    d[z]=d[j]
                    for b in w:w[b][z]=w[b][j]
                    continue
            d[z]=d[z].max()
            for b in w:w[b][z]=w[b][z].mean()
    X[:,2]+=d;r['P'][v]=X;w={b:x for b,x in w.items() if b in e.pal[n]} if isinstance(e.pal.get(n),(set,list,dict,tuple)) else {b:x for b,x in w.items() if b in e.pal};tot=np.maximum(sum(w.values()),1e-6);e.weigh(n,v,{b:x/tot for b,x in w.items() if x.any()});r['done'][v]=True
    print(e.m,'on top of the skirt',n,len(v),'forward up to',d.max().round(3),{b:round(float(x.mean()),2) for b,x in w.items() if x.mean()>.08})
def onto(e,n,ids,m,gap):
    """pieces ids of shape n: weights of the outer side of the cape m behind the back, and at least gap outside it; both as they are by now, shortened or not"""
    from scipy.spatial import cKDTree
    q=e.sh[m];P=q['P'][:len(q['P0'])];f=e.faces(m,0);f=f[e.kept(m,0)];f=f[P[f][:,:,2].max(1)<.0];g=(np.stack(np.meshgrid(*[np.arange(6)]*2),-1).reshape(-1,2)+1/3)/6;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)]
    S=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);F=np.repeat(f,len(g),0);G=np.tile(g,(len(f),1));t=cKDTree(S[:,:2]);r=e.sh[n];v=np.setdiff1d(np.flatnonzero(np.isin(e.pieces(n),ids)),np.fromiter(r.get('newn',{}),int));X=r['P'][v].copy()   # not what became trousers
    near=t.query_ball_point(X[:,:2],.012);k=np.array([(lambda c:c[S[c,2].argmin()] if len(c) else t.query(x[:2])[1])(np.array(c,int)) for c,x in zip(near,X)]);T=cKDTree(X[:,:2]);low=np.array([X[c,2].max() for c in T.query_ball_point(X[:,:2],.012)])
    d=np.minimum(S[k,2]-gap-low,0);d=np.array([d[c].mean() for c in T.query_ball_point(X[:,:2],.02)]);X[:,2]+=d;r['P'][v]=X;w={}
    for j in range(3):
        for b in range(q['W'].shape[1]):
            nm=q['bone'][q['I'][F[k,j],b]].astype(str)
            for x in np.unique(nm):w.setdefault(x,np.zeros(len(v)));w[x]+=np.where(nm==x,q['W'][F[k,j],b]*G[k,j],0)
    e.weigh(n,v,{b:x for b,x in w.items() if b in e.pal and x.any()});print(e.m,'onto',n,len(v),'moved',np.abs(d).max().round(3),{b:round(float(x.mean()),2) for b,x in w.items() if x.mean()>.05})
def go(a):

    if os.environ.get('TRY'):KEEP.setdefault(a[0],{}).update(eval(os.environ['TRY']))
    if os.environ.get('AUTO'):KEEP.setdefault(a[0],{}).update(auto=float(os.environ['AUTO']),hem=None)
    try:build(*a)
    except(Exception,SystemExit):   # a SystemExit would end the worker, and the pool would wait for ever
        import traceback;print("Traceback",a[0],traceback.format_exc()[-900:])
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:p.map(go,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]],1)
