"""Rider outfits that keep the hips of the normal outfit: the belt, buckles, cages, chains and the cloth down to the height H stay as they are, on their own bones, and only
what hangs below goes; the trousers of ride.py come out from under it. python3 peplum.py OUT_DIR CD_...    KEEP {outfit: options} below.

H     the height where the cloth ends (bind pose; the crotch is at .84)
whole pieces whose lowest point is less than this below H stay whole
gone  {shape: pieces} that go wholly; stay {shape: pieces} that stay wholly
hem   (width, picture of the texture): a border along the cut edge"""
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
_k('131',paint=[_q(.12,.36,.60,.42)])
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
_k('012',capes={'Dress':{1:1.12}})
OLD=()   # built by recipes.py once; all go through here now
for m_ in '034 034y 049y'.split():_k(m_,own=True,only={})
_k('101',gone={'PartsA':[0]})   # the shawl over both arms trailed through every saddle
_k('006',capes={'Dress':{6:.95}})
for m_ in '024 145'.split():_k(m_,capehem=.10)
# cut above the saddles, these showed that there is nothing under their skirts: riding trousers down to their own legwear
_k('x06',own=False,ride=dict(hem=.6))
for m_ in '002x 003 005x'.split():_k(m_,own=False)
from legfit import fit
from attached import tidy
import json
CUTS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cuts.json')))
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
        # faces of the middle only
        for l in range(len(e.S[n][2])):
            fl=e.faces(n,l);z=mid[fl].all(1)|(mid[fl].any(1)&~(mid|top)[fl].all(1)&~(mid|bot)[fl].all(1))&k[fl].all(1);e.lose(n,l,z)
    return keep,(np.concatenate(C) if C else np.zeros(0,int))
def build(m,out,**o):
    p,r,before,after=(list(R.get(m,()))+[None]*4)[:4];e=Edit(m);o={**dict(H=.79,whole=.2,front=.05),**KEEP.get(m,{}),**o};H=o['H'];cc=CUTS.get(m) or {};of=lambda d,n:(cc.get(d) or {}).get(n[len(m)+1:],[]);s=pick(e,**(o.get('pick',p) or {}))
    r=dict(r or {});k=r.pop('skin',{});r.pop('keep',0);r.pop('waist',0);[r.pop(x,0) for x in('cuts','put','plain')]
    if m in LEGS and o.get('legs',True):k={**{a:b for a,b in (k or {}).items() if a in('blur',)},'paint':LEGS[m]}
    if 'paint' in o:k={'paint':o['paint']}
    k=dict(k or {});src=k.pop('src',None);r.update(plain=(.965,0),utop=round(max(0.,min(max(cc.get('H') or [0]),1.08)+.03-.97),3),fit=8,gusset=0);r.setdefault('taper',.06);own=o.get('own',False) or 'skin' in ((list(R.get(m,()))+[None]*2)[1] or {}) and R[m][1]['skin'] is None   # with its own trousers under the skirt: no new ones
    if own and m in HIPS and not o.get('nohips'):   # but nothing of them under the hip: short ones, down to its own legwear
        own=False;h_,pic=HIPS[m];r={**{'hem':h_,'knee':.07},**{x:y for x,y in r.items() if x in('crotch','flat','zc')}} if h_ else r;k=k if 'paint' in o or k.get('paint') and (h_ or 0)<.62 else {'paint':[_q(*pic)]} if pic else {};r.update(plain=(.965,0),utop=round(max(0.,min(max(cc.get('H') or [0]),1.08)+.03-.97),3),fit=8,gusset=0);r.setdefault('taper',.06)
        if h_:r['hem']=h_;r['shin']=h_+.03   # the legs below them stay
        t_={n:np.flatnonzero(np.isin(e.pieces(n),of('cut',n))&(e.sh[n]['P0'][:,1]<.97)) for n in e.sh if of('cut',n)};s={n:np.union1d(s.get(n,np.zeros(0,int)),t_.get(n,np.zeros(0,int))).astype(int) for n in {**s,**t_}};s={n:v for n,v in s.items() if len(v)}
    if not own:e.skin=r['sk']=Skin(e,src(e,s) if src else s,**{'top':.97,**k})
    st={};spare=np.zeros((5,2),int)
    for n in e.sh:   # what stays
        if n not in s and not any(n in e.named(a) for a in {**o.get('only',{}),**o.get('also',{})}) and not any(of(x_,n) for x_ in('cut','gone','cape','tail')):continue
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
        for i_,h_ in cape.items():   # capes: level, with their own hem
            b_,h0=next((x_[i_] for a_,x_ in bd.items() if n in e.named(a_) and i_ in x_),(.08,0));b_=o.get('capehem',0.);kk_=~g&(big==i_)   # plain: with its own hem moved up most of them crumpled
            if kk_.any():kp,mv=bandup(e,n,pc,max(h_,h0 or 0),b_,P[:,1],kk_,o.get('even',.7));bk|=kk_;q['hold'][kk_]=kp[kk_];bands_.append(mv);cut|=kk_
        z=np.setdiff1d(np.flatnonzero((cut|g|np.isin(pc,sm)&~w)&~q['hold']),s[n])
        if len(z):e.hide(n,z)   # what hangs on other bones goes as well
        st[n]=dict(P=q['P0'].copy(),W=q['W'].copy(),I=q['I'].copy(),uv=q['uv'].copy());c=clip(e,n,cut&~bk,H,Y);c=np.concatenate([c]+bands_).astype(int);st[n].update(P=q['P'].copy(),W=q['W'].copy(),I=q['I'].copy(),uv=q['uv'].copy(),c=c)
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
                    if y0<0:j=k[y[k]>-y0];q['done'][j]=True;q['uv']=q['uv'].copy();q['uv'][j]=q['uv'][k[np.abs(y[k]+y0+.06).argmin()]];q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),j).astype(int);continue   # one color
                    a=k[np.abs(y[k]-y0)<.03];q['uv']=q['uv'].copy();j=k[y[k]>y0];q['uv'][j,1]=np.median(q['uv'][a,1]);q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),j).astype(int)
    if not own:fit(e,s)
    if 'boots' in o:e.boots(e.named('Dress')[0],*o['boots'])
    print(m,getattr(e,'lay',None));r_=finish(e,out);tidy(e,out,finish);return r_
def go(a):
    if os.environ.get('TRY'):KEEP.setdefault(a[0],{}).update(eval(os.environ['TRY']))
    if os.environ.get('AUTO'):KEEP.setdefault(a[0],{}).update(auto=float(os.environ['AUTO']),hem=None)
    try:build(*a)
    except(Exception,SystemExit):   # a SystemExit would end the worker, and the pool would wait for ever
        import traceback;print("Traceback",a[0],traceback.format_exc()[-400:])
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:p.map(go,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]],1)
