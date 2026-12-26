"""What single outfits need when their own skirt is laid round the legs (wrap.py); all others go without an entry. {outfit: options of peplum.wrapped / wrap.wrap}"""
W={}
def w(m,**k):W.setdefault('CD_'+m,{}).update(k)
w('038y',leave={'Dress':[0]})   # armour and trousers in one piece, no cape
w('048y',gone={'PartsB':[*range(40)]});w('090y',gone={'PartsB':[*range(40)]})   # the crossbows at the hips: half of one had stayed
w('034',hem=.62)   # a narrow front point down to the shin
w('052',hem=.12);w('102',hem=.12)   # no legs under them: down to the shoes
w('113',crop={'Keep':[(.185,[0]),(.55,[1])]},hem=.40);w('113w',crop={'Dress':[(.185,[0]),(.55,[1])]},hem=.40)   # the red underskirt came through, and the folded ruffle at the hem was torn to strips round a leg
w('102',front={'Dress':{(7,14):(.72,.05,.98,.02,False,None,.45)}},oneside={'Dress':[7]},leave={'Dress':[7,14]})   # the long gold sash, whole
w('006',capes={'Dress':{6:1.0}})   # the purple panel on the cloak ends with it
w('100',close={'Dress':{1:.80}},level={'Dress':{0:.46}},nolining={'Dress':[0]},over={'Dress':{0:.012}},line={'Dress':{0:.006}})   # the overskirt level, with its trim; the navy skirt all round
# found at the second look, all from three sides
w('020',over={'Dress':{4:.022}});w('020y',over={'Dress':{2:.012}})   # the underskirt came through the upper one at the knee
w('086',lose={'Dress':[(2,155,195,.72,.81),(11,155,195,.70,.81)]});w('018',lose={'Dress':[(0,100,270,.5,.72)]});w('026y',lose={'Dress':[(17,170,270,.45,.80)]})   # tips of the hem that hung under the thigh
w('034',lose={'Dress':[(9,120,270,.5,.74)]});w('101',lose={'Dress':[(3,150,270,.3,.52),(4,150,270,.3,.52)]});w('049y',lose={'Dress':[(0,100,270,.3,.88)]});w('047y',lose={'Dress':[(1,150,270,.3,.52)]})
w('031',lose={'Dress':[(2,170,270,.3,.52)]});w('x06',lose={'Keep':[(0,150,270,.3,.52)]})
w('007',gone={'Keep':[2,4]});w('041',crop={'Dress':[(.80,[5])]})   # the vine and the ends of the bow, longer than the skirt
w('038y',gone={'Dress':[17,25,34,32]});w('033',gone={'Dress':[66]});w('048y',gone={'PartsB':[*range(40)],'Dress':[59]});w('050',gone={'Dress':[19]})   # a sword that went through the knee, a ribbon on edge, holders of what is gone
w('119',gone={'PartsA':[*range(60)],'Dress':[18]});w('030',leave={'Dress':[7,9]})
w('054',leave={'Dress':[0,1,8,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,41,42,47,58]})   # short frills that end above the saddle: whole
w('054y',lose={'Dress':[(1,120,270,.6,.80),(5,-90,270,0,.60)]});w('034y',lose={'Dress':[(6,-90,270,.70,.80)]});w('090y',lose={'Dress':[(12,-90,270,.4,.6),(1,-90,-40,.4,.60),(1,215,270,.4,.60)]})
w('002x',lose={'':[(1,-90,-20,.3,.52),(1,200,270,.3,.52)]});
w("012",crop={"Dress":[(.195,[0])]})   # its train lies flat on the ground: torn round the leg
w('006',onto={'Dress':([6,87,91],'Mant',.045)},gone={'Dress':[38,69]})   # the cloak came through the purple strip
w('003',leave={'PartsA':[2]},front={'PartsA':{(2,):(.78,.05,1.02,.07)}})   # the red panel with the gold leaves, from the chest to under the belt
w('136',but={'Dress':[103,125,126,127,128]},ride={'Dress':[([125,126,127,128],3,None),([103],3,.86)]},leave={'Dress':[13,41]},front={'Dress':{13:(.82,0),41:(.90,0)}})   # the leather strips lie on the blue apron and go with it
# found next to the normal outfit, all 101 (2026-12-26)
def also(m,k,x):   # adds to what an outfit has: {shape: [pieces]} or {shape: {piece: value}}
    d=W.setdefault('CD_'+m,{}).setdefault(k,{})
    for n,v in x.items():d[n]={**d.get(n,{}),**v} if isinstance(v,dict) else [*d.get(n,[]),*v]
also('117','leave',{'Dress':[66,68,101,102,103,104,112,116,118,119,143,144,146,148,149,151,153,171,192,208,211,213,215,219,220]});also('024','leave',{'Dress':[6]});also('038y','leave',{'Dress':[14]})   # on one leg already
also('050y','leave',{'Dress':[5,6]})   # the golden star is one stiff thing from the belt to its point
also('007','but',{'Dress':[5,8,66,106,108,109,111]});also('007','front',{'Dress':{(5,8,66,108,109,111):(.76,.07,1.02,.02),(106,):(.78,.09)},'Keep':{(0,):(.80,.0,1.0,.05,False,(.07,.12,0))}})   # the sash of leaves with its flowers lies over the white skirt
also('050','gone',{'Dress':[3,14,21]})   # the frill down the middle, that has no cloth to lie on between the legs
also('046y','leave',{'Acc':[7,9]});also('046y','front',{'Acc':{7:(.86,0),9:(.88,0)}})   # the apron with the fringe, over the lap
also('004','gone',{'PartsA':[*range(20)]});also('x04','gone',{'PartsA':[*range(20)]})   # half a sword knot without its sword
also('109','but',{'Dress':[0,3,4,16,18,19,20,21,22,23]});also('109','front',{'Dress':{(4,):(.72,.08,1.02,.10),(18,20,22):(.80,.08,1.02,.08),(16,):(.90,.02,1.02,.05),(3,):(.80,.03,1.02,.10),(19,21,23):(.86,.03,1.02,.06)}})
also('049y','but',{'Dress':[0,7,8,9,18]});also('049y','front',{'Dress':{(0,18):(.76,.05,1.02,.07),(7,):(.83,.03,1.02,.06),(8,):(.87,0),(9,):(.87,0)}});also('095','lose',{'Dress':[(16,140,270,.5,.9)]});also('106x','level',{'Dress':{1:.46,2:.46}})
for m_ in('097y','x04'):W.setdefault('CD_'+m_,{})['apron']=False   # these front panels look better laid on the legs
also('095','but',{'Dress':[17,39,40,41]});also('095','front',{'Dress':{(17,39,40,41):(.72,.05,1.0,.10)}});also('018y','noapron',{'Dress':[53]})
for m_ in('004','x04','024'):W.setdefault('CD_'+m_,{})['whole']=False   # these capes go into the high saddles at full length; every other cape stays whole (mount_capes.py lays it over the mount)
also('024','but',{'Dress':[1],'DressA':[0]});also('024','leave',{'Dress':[4,5,11]});also('024','front',{'Dress':{(1,):(.74,.012,.97,.06,True)},'DressA':{(0,):(.74,.012,.97,.06,True)}})   # slit to the hip on both sides: a short panel in front and one behind
W.setdefault('CD_024y',{})['apron']=False;also('024y','but',{'Dress':[0,10,11],'Keep':[0]});also('024y','front',{'Dress':{(0,11):(.70,.05,1.0,.0,True),(10,):(.68,.06,.95,.0)},'Keep':{(0,):(.77,.055,.94,.05)}})   # the pleats, the string of shells and the gown's own front
also('018','but',{'Dress':[9,14,20]});also('018','front',{'Dress':{(20,9,14):(.76,.05,1.02,.07)}})   # the leather panel under the red cloth, and the skull on it
also('131','front',{'Dress':{(0,):(.74,.08,1.02,.05,False,(.10,.18))}})
also('142','front',{'Dress':{(0,):(.72,.05,.97,.05,False,(.09,.15))}})
w('115',loose=(.018,.018),depth=.022)
also('019y','front',{'Dress':{(1,61,63,65,67,69,97,100,102,104):(.74,.06,1.0,.06,False,(.12,.20))}})   # the string of tassels
also('031y','leave',{'Dress':[4,15,57,72,73]});also('031y','gone',{'Dress':[11]})
w('108',leave={'Dress':[19,23,28,138,140,142,143,144,146],'Far':[0]})   # the braid and the fur over the saddle, as on the normal outfit
also('108','but',{'Dress__Mat_Dress':[4]});also('108','front',{'Dress__Mat_Dress':{(4,):(.80,.06,1.02,.07),(0,):(.80,.0,1.0,.05,False,(.07,.12,0))}})
also('106x','leave',{'Dress':[*range(28,78)]});also('106x','front',{'Dress':{(76,77):(.72,.09,1.03,.05),(0,):(.80,.0,1.0,.05,False,(.07,.12,0))}})
also('038y','lose',{'Dress':[(5,-90,270,.70,.955)]})   # the strap of the sword
also('002x','leave',{'Mat_Dress':[*range(73,83),*range(82,87)]});also('002x','front',{'Mat_Dress':{(1,*range(73,87)):(.70,.08,1.0,.0,False,(.12,.18))}})
also('095','leave',{'Dress':[*range(26,34)]})   # the chain at the wrist, whole
also('106','flatuv',{'Dress':{0:(.67,.90,.66)}})   # the lap closed between the legs; the painted shade of the scales no longer lay under them
also('309b','front',{'Dress':{(0,):(.72,.05,1.0,.03,False,(.115,.16)),(1,):(.80,.0,1.0,.05,False,(.14,.20,0))}});also('126','front',{'Dress':{(0,):(.72,.06,1.0,.05,False,(.115,.16)),(3,):(.80,.0,1.0,.05,False,(.14,.20,0))}})   # the stole and the painted strip down the middle
also('022x','but',{'Keep':[*range(1,19)]});also('022x','leave',{'Keep':[*range(2,19)]});also('022x','front',{'Keep':{tuple(range(1,19)):(.64,.06,1.0,.05)}})   # all rows of the bone plates
also('113w','leave',{'Dress':[2]});also('113w','lose',{'Dress':[(2,0,360,.0,.84)]})   # the two ribbons of the bow behind
also('141','gone',{'Dress':[32,33,34,35,40,41,42,43]})   # the fringe of the sash, off its end
F='front'   # more panels down the middle that were parted between the legs, with their trim
also('093',F,{'Dress':{(0,):(.74,.06,1.0,.06,False,(.115,.15))}});also('090y',F,{'Dress':{(1,):(.74,.06,1.0,.06,False,(.12,.19))}});also('048y',F,{'Dress':{(0,):(.74,.06,1.0,.06,False,(.085,.12))}})
also('049',F,{'Dress':{(0,):(.74,.06,1.0,.06,False,(.12,.13),1.,True)}});also('145','but',{'Dress':[21,23,28,29]});also('145',F,{'Dress':{(0,21,23,28,29):(.72,.06,1.0,.06,False,(.115,.12),1.,True)}})
also('005','but',{'Dress':[3]});also('005','leave',{'Dress':[32,34,36,38,40,43,45,46,49,50,52,54,56,58]});also('005',F,{'Dress':{(3,32,34,36,38,40,43,45,46,49,50,52,54,56,58):(.72,.07,1.02,.12)}})
W['CD_050']['gone']={'Dress':[19]};also('050','leave',{'Dress':[3,14,21]});also('050',F,{'Dress':{(1,3,14,21):(.70,.06,.98,.05,False,(.09,.095),1.,True)}})
also('031y','leave',{'Dress':[0]});also('054y','leave',{'Dress':[4,5,11,12,13,26]});also('024y','leave',{'Dress':[1,2]});also('035','leave',{'Dress':[1]})   # long sashes, drapes and a fur at the hip keep their length beside the leg
also('107','leave',{'Dress':[22,24,25,*range(32,44)],'Dress_Keep':[*range(2,8)],'PartsA':[*range(9,53)],'PartsA_Keep':[1,2,6]});also('107','but',{'Dress_Keep':[1]});also('107',F,{'Dress_Keep':{(1,*range(2,8)):(.74,.06,1.0,.10)}})   # both sashes with their fringe, the feathers of the sleeves
also('046y','leave',{'Dress':[4,5]})   # the flaps of the coat end above the saddle
also('035','leave',{'Dress':[7]})   # the dagger
also('028','leave',{'Dress':[9]})   # the long end of its belt
also('093','leave',{'Dress':[8,9,25,37,48,49,77,78,79,126,127]})   # the dagger with its rings and cords, the end of the sash behind
for m_,v_ in {'142':[9,10],'086':[20],'120':[39],'044':[49],'032':[9],'107':[1],'049':[1,4],'020':[10],'145':[13,14],'022x':[21,23],'097y':[23,24]}.items():also(m_,'hard',{'Dress':v_})   # sheaths, pouches, a book, hip plates
also('086','leave',{'Dress':[9]});also('133','leave',{'Dress':[9,10]})   # the sash and the gold drapes at the hip end above the saddle
w('120',short=.62);w('142',short=.52)   # the long tail of the coat, the flap behind: up to the thigh
also('145',F,{'Dress':{(0,21,23,28,29):(.72,.06,1.0,.06,False,(.088,.092),1.,True)}})
also('089','leave',{'Dress':[0,7,15,18,19,80,114,139,143,145,146,147,152]});also('044','leave',{'Dress':[0,2,4,5,14,22]})   # end above the saddle's side and turn with the thighs already: as they are
# short skirts that end above the saddle and spread with the thighs already: they stay as designed; the back sits in front of the saddle's back and the front rises over the pommel
for m_ in '025 035 041 047 051 115'.split():w(m_,asis={})
w('046',asis=dict(lift={'Dress':[24,27]}));w('136',asis=dict(top=.86,trim=.03))
for m_ in '033 044 086 046y 028 047y'.split():w(m_,asis={})
w('097y',asis=dict(top=.93))
for m_ in '054y 089 133 044y 053y 022x 043'.split():w(m_,asis=None)   # nothing in the middle in front
for m_ in '143 090y'.split():w(m_,asis=dict(front=True))
w('090y',asis=dict(front=True,out={'Dress':{62:.02,63:.02}}));w('018',asis=dict(only={'Dress':[20]},h=.75,inner=.12,outer=.2,top=.95,flat=True));w('095',asis=dict(only={'Dress':[0]},top=.95,deep=True,more=[dict(only={'Dress':[17]},h=.77,inner=.2,outer=.3,top=.95,trim=.1,flat=True)]))
w('042',asis=dict(top=.88,trim=0))
w('x06',keepabove=None)   # its hip plates are better laid round the thigh
w('007',asis=None)   # its robe follows the legs already
w('002x',asis=dict(only={'Mat_Dress':[1]},flat=True,h=.72,top=.92,inner=.2,outer=.3,trim=.10))   # its trousers are its own; only the long panel in front gets shorter, under the gold knots
w('023y',asis=None);w('120',asis=dict(arch=False,arms=True));w('049y',asis=dict(front=True,arch=False),lose={})
w('086',asis=dict(arms=True))   # the daggers at their hips hang clear of the saddle
w('104',keepabove=.66);w('018y',asis=dict(only={'Dress':[1]},deep=True));w('117',asis=None)
for m_ in '038 035y 034y 093 019y'.split():w(m_,asis=dict(front=True,arch=False))
w('032',keepabove=.66);w('034',asis=dict(front=True))
W['CD_026y']['but']={'Dress':[4,15,16,29,55,56,76,113,114,115]};W['CD_026y']['leave']={'Dress':[15,16,55,56,76,113,114,115]};W['CD_026y'][F]={'Dress':{(4,):(.76,.0,1.0,.06),(29,):(.70,.02,.82,.04)}}   # the fur knot stays as it is, its tail is shorter
W['CD_035y']['but']={'Dress':[32,40]};W['CD_035y'][F]={'Dress__Mat_Dress':{(40,32):(.75,.03,1.02,.05)}}   # the flap with its emblem
W['CD_034'].pop('hem');W['CD_034'].pop('lose');w('034',asis=dict(only={'Dress':[9]},flat=True,h=.72,inner=.14,outer=.2,top=.95,trim=.04))
w('164',keepabove=None,over={'Dress':{11:.016,33:.016,34:.016,35:.016}});also('164','leave',{'Dress':[12,13]})   # the green flaps stay above the red skirt over the thighs
also('164','over',{'Dress':{33:.018,35:.018}})   # the lower edge of the green flaps stands clear of the thigh
# third look, close up (2026-12-26)
also('309b','front',{'Dress':{(1,):(.72,.0,1.0,.05,False,(.10,.16,0))}})   # the lap closed under the stole
also('x06','over',{'Keep':{0:.022}})   # the purple skirt stays under the white cloth over the thigh
also('042y','leave',{'Dress':[25,46,47,48]});also('042y','front',{'Dress':{(25,46,47,48):(.955,.012,1.08,.02)}})   # the red flap whole with its clasps, over the apron
# all 101 looked at, front and back
W['CD_049'][F]={};also('049',F,{'Dress':{(0,):(.72,.0,1.0,.05,False,(.10,.16,0))}})   # the apron parts over the thighs; the lap is closed
W['CD_050'][F]={};also('050',F,{'Dress':{(1,):(.72,0,.92,.05,False,(.08,.14,0)),(3,14,21):(.74,.03,.98,.05)}})
also('052y','leave',{'Dress__Mat_Dress':[0]})   # the overskirt hangs beside the thigh in its own folds
W['CD_101'].pop('lose');w('101',asis=dict(front=True,arch=False))   # both halves of its skirt go with the legs already
also('037','gone',{'Dress':[20]})   # the short trousers under the skirt, not seen
also('025y','leave',{'Dress':[74,75,90,91]});also('025y',F,{'Dress':{(90,91,74,75):(.80,.04,1.02,.06)}})   # both ribbons with their drops
W['CD_048y']['gone']['Dress']=[];also('048y','leave',{'Dress':[59,61]})   # the ties at the belt
also('x07','still',{'Dress':[*range(2,23),*range(26,33),*range(36,147)]})   # plates, chains and leaves round the hip keep their shape
w('107',asis=dict(front=True))   # slit at the sides: the panel behind hangs beside the saddle, the one in front lies on the thigh
W['CD_049y'][F]['Dress'][(0,18)]=(.76,.05,1.02,.07,False,(.30,.31));W['CD_049y'][F]['Dress'].pop((7,));also('049y','gone',{'PartsA':[0,1,2,3,4]})   # behind, the apron hangs as it always did; the pan goes with its handle
also('113','rest',{'Dress':[15,35]});also('024y','rest',{'Dress':[7,13,27]})   # settle.py: a belt over a bodice, a ring that holds a bow
also('048y','leave',{'Dress':[57,58,62]});also('048y','rest',{'Dress':[4,57,58,62]})   # the belt with its brooch and three tassels behind
also('101','rest',{'Dress':[1]});also('101',F,{'Dress':{(20,):(.78,.05,.96,.07),(25,):(.78,.05,.96,.07)}})   # its jewel stays in front of the panel
also('051y','leave',{'Dress':[71,102,132,133]})   # the yellow loop and the two tassels behind
also('047','rest',{'Dress':[0,1,7]})   # shirt and belt behind
also('145','still',{'Dress':[21,23,28,29]});W['CD_145']['front']['Dress']={(0,):(.72,.05,.90,.06,False,(.10,.11),1.,True)}   # the panel comes out from under the belt, the two loops stay on the belt
# after the critics of all 101 (2026-12-26): the front rises in a wide even curve, the sharp bite over the pommel looked torn
for m_ in('115','046','097y','041','042','107','028','136','086'):W['CD_'+m_]['asis'].update(outer=.26,inner=.03)
W['CD_097y']['asis'].update(top=1.02);W['CD_115']['asis'].update(top=.95)
for m_ in('042','042y'):also(m_,'rest',{'Mant':[0,1,2]})   # the cape on one shoulder: pressed clear of the saddle it tore below the emblem
W['CD_090y']['front']['Dress'][(1,)]=(.74,.06,1.,.06,False,(.04,.26))   # no step between the short front and the long side
# long front panels are not squashed any more: cut at the lap with their picture whole (cut), or gone up as they are with trim and fringe (slide), or the picture kept in its size (pic); wrap.py
W['CD_034']['pic']={'Dress':{(9,):('crop',None)}}
W['CD_002x'].update(cut={'Mat_Dress':{(1,):(.70,.90,.03)}},asis=dict(front=True,arch=False),front={})
W['CD_107'].update(slide={'Dress_Keep':{(1,2,3,4,5,6,7):(.73,1.0,.06,9,.035)}},front={});W['CD_107']['asis'].update(deep='z')
# the two edges of a skirt open in front or behind meet on the inside of the leg (shut), and a hem below the knee goes up behind it early enough (bend, knee): torn slits and corners hung there
for m_ in '135 142 108 103 102 012 104 129 026y 106 106x 113w 309b 109 126 024 024y 010 010x 042y 006 x06 031 031y 033y 032 030 119 x07 004 x04 049 048y 051y 050 050y 052y 005 005x 091 091y 020 020y 145 087 094'.split():w(m_,shut=(40,40),bend=(96,132),knee=.32)
for m_ in('002','037','113'):w(m_,shut=(40,40))   # their cuffs and frills fold up when the hem rises
def lap(m,ids,**k):   # front panels that keep their own joints until cut, slide or panel (wrap.py) puts them over the lap: ids {shape: [pieces]}
    d=W.setdefault('CD_'+m,{});d['front']={};also(m,'leave',ids);d['noapron']={**d.get('noapron',{}),**ids};d.update(k)
lap('109',{'Dress':[4,16,18,19,20,21,22,23,37]},cut={'Dress':{(4,):(.73,1.0,.10)}},slide={'Dress':{(18,19,20,21,22,23):(.78,.98,.10,9,.01)}});W['CD_109']['front']={'Dress':{(3,):(.80,.03,1.02,.10)}}   # the half-round flap at the belt whole, in front of the straps
lap('020y',{'Keep':[*range(1,80)]},cut={'Keep':{(1,):(.71,1.05,.09),(2,):(.74,.99,.09,9,-.006),tuple(range(3,80)):(.74,1.05,.10,9,.004)}})
lap('052y',{'Dress':[12]},slide={'Dress':{(12,):(.72,1.04,.05,9,.0)}})
lap('026y',{'Dress':[4,15,16,55,56,76,113,114,115]},cut={'Dress':{(4,15,16,55,56,76,113,114,115):(.72,1.0,.09)}});also('026y','gone',{'Dress':[29]})   # the ends of the sash hung down into the saddle below its knot
lap('101',{'Dress':[20,25]},slide={'Dress':{(20,):(.78,.96,.07)}},cut={'Dress':{(25,):(.785,1.0,.05),(4,):(.74,1.0,.02,.09)}})
lap('095',{'Dress':[17,39,40,41]},slide={'Dress':{(17,):(.765,.98,.12,9,.0)}},asis=dict(only={'Dress':[0]},top=.95,deep=True))
lap('024y',{'Dress':[0,10,11],'Keep':[0]},but={},cut={'Dress':{(0,11):(.70,1.0,.06),(10,):(.72,.95,.07,9,.005)},'Keep':{(0,):(.77,.94,.055)}})
lap('050',{},panel={'Dress':{(1,):('cut',.72,.965,.0,.10)}},cut={'Dress':{(3,):(.77,.95,.01),(21,):(.785,.95,.01)}});W['CD_050']['gone']['Dress']=[14,19]
lap('049',{},panel={'Dress':{(0,):('cut',.70,.965,.025,.135,-.014)}})
lap('048y',{},panel={'Dress':{(0,):('cut',.72,1.0,.03,.085)}})
lap('145',{'Dress':[]},panel={'Dress':{(0,):('slide',.72,.92,.015,.093)}},clear=True);W['CD_145']['noapron']={'Dress':[0]}
lap('046y',{'Acc':[7,9]},slide={'Acc':{(7,9):(.745,1.08,.12,9,.01)}})
lap('031y',{'Dress':[4]},slide={'Dress':{(4,):(.71,.96,.08)}});d=W['CD_031y'];d['depth']=.02;d.pop('bend',None);d.pop('knee',None)   # its narrow hem crumpled when it rose behind the knee
W['CD_108']['front']['Dress__Mat_Dress'][(4,)]=(.80,.10,1.02,.07)
d=W['CD_006'];d['onto']={};d['gone']={};d['clear']=True   # the purple panel hangs from under the hood, below the chain with the heart, as on the normal outfit
also('102','level',{'Dress':{3:.55}});W['CD_106']['flatuv']['Dress']={0:(.67,.935,.66)};W['CD_104']['shut']=(60,60)
W['CD_113']['hem']=.33   # down over the joint of its two leg skins, which nobody sees under the gown
d=W['CD_010'];d['over']={'Dress':{i:.016 for i in range(13,31) if i!=25}};d['gone']={**d.get('gone',{}),'Dress':[*d.get('gone',{}).get('Dress',[]),*range(88,141),*range(177,229)]}   # the flowers sit on the cloth; the thin second string of beads hung in pieces over the bent leg
W['CD_024']['cut']={'Dress':{(1,):(.72,.95,.03,.32)},'DressA':{(0,):(.72,.95,.025,.32)}}   # the front of the slit skirt, one clean edge over the lap
P_=[7,*range(14,23),*range(31,38)];also('126','leave',{'Dress':P_});also('126','rest',{'Dress':P_})   # the case with the brushes lies on the thigh as it is
also('052y','rest',{'Dress':[0]})
W['CD_019y']['front']={'Dress':{(1,):(.74,.06,1.0,.06,False,(.12,.20))}};P_=[61,63,65,67,69,72,96,97,100,102,104,107,118,119,120,122,123,124,126,127,128,131,134,139,155,159,160,161];also('019y','leave',{'Dress':P_});also('019y','rest',{'Dress':P_})   # the string of tassels hangs free
P_=[22,25,26,47,51,53,56,57,58,*range(132,136),191,192,198,199,201,202];lap('037',{'Dress':[4,5,23,35]},slide={'Dress':{(4,):(.66,.97,.05)}},cut={'Dress':{(5,35,23):(.645,.93,.05,9,.016)}});also('037','leave',{'Dress':P_});also('037','rest',{'Dress':P_})   # the jewel, its link and the pendant in one line over the sash
W['CD_020']['over']={'Dress':{4:.032}}
P_=[59,61,73,75,78,79,92,93,95,96];also('048y','leave',{'Dress':P_});W['CD_048y']['panel']={'Dress':{(0,):('cut',.72,.975,.014,.085)}}   # the ends of the cord in front of the panel
P_=[47,48,*range(50,55),*range(56,61),62,63,*range(65,79)];also('094','leave',{'Dress':P_});also('094','rest',{'Dress':P_})   # the chain about the hip stays linked
d=W['CD_005']['front']['Dress'];d[[*d][0]]=(.72,.095,1.04,.12)
d=W['CD_109'];d['front']={};also('109','leave',{'Dress':[3]});also('109','rest',{'Dress':[3]});d['cut']={'Dress':{(4,):(.73,.98,.10,.125,.0)}};d['slide']={'Dress':{(18,19,20,21,22,23):(.78,.98,.115,9,.016)}};d['lose']={'Dress':[(3,0,360,.0,.97)]};d['hem']=.15   # the panel with its border over the thighs, the wide trousers down to the shoes; the tail came down in a spike beside the saddle
also('094','soft',{'Dress':[*range(47,79)]})   # stiff.py: links that share their joints with the next link stay linked
P_=[*range(15,26),59,60,*range(62,76),*range(80,138),150,151,152,157,158];also('005','rest',{'Dress':P_});also('005','soft',{'Dress':[59,63]})   # the belt of discs and beads stays about the waist
also('048y','rest',{'Dress':[57,58,62,72,74,76,77,80,81,89,90,91,94,99,100,101,102,105,106,109,110]})
also('094','still',{'Dress':[*range(47,79)]});also('005','rest',{'Dress':[*range(15,26),*range(59,170)]})
def whole(m,ids):   # chains, belts and tassels that keep their own joints and places through every step
    for k in('leave','still','rest','soft'):also(m,k,ids)
whole('094',{'Dress':[46]});whole('005',{'Dress':[*range(15,26),*range(58,170)]})
whole('107',{'Dress':[22,24,25,*range(32,44)],'PartsA':[*range(9,53),55]})
whole('006',{'Dress':[3,8,12,13,28,*range(26,31),33,34,38,41,46,47,49,52,53,*range(56,64),66,68,69,72]})
also('107','gone',{'PartsA':[27,28,29,30,31,46,47,32]})   # the middle chain ends above the lap
also('107','gone',{'PartsA':[9,10,11,42,12]})
whole('010x',{'Dress':[43,44,*range(51,112)]});W['CD_010x'].get('gone',{}).pop('Dress',0)
whole('010',{'Dress':[*range(32,35),*range(47,80),81,83,87,*range(143,176)]})
w('010',hem=.2,crop={'Dress':[(.11,[0])]});W['CD_010']['over']['Dress'].update({24:.03,26:.03})   # the gown reaches the shin with its whole border, its ruffled edge short and straight
w('010x',hem=.2)
for m_ in '050 031 031y 032 004 x04 048y 101 104 026y 109 002 x07 135 142 108'.split():w(m_,hem=.2)   # long cloth reaches the shin, with its whole pattern: squeezed in at the knee its hem was torn
for m_ in '126 113 020 020y 091y 042y 030'.split():w(m_,hem=.2)
whole('004',{'Dress':[3,10,11,12,13,14,44,48,50,53,58]});whole('x04',{'Dress':[4,9,10,11,12,13,53,57,59,62,66]})   # the tabs of the belt with their studs
whole('037',{'Dress':[22,23,26,35,47,51,56,57,58,198,199,201,202]})   # the long pendant
W['CD_041']['asis'].update(h=.77);w('037',push={'Dress':[([22,26,47,51,56,57,58,198,199,201,202],.018,.018),([23,35],.018,.018)]});w('004',push={'Dress':[([11,44],.012,.05)]});w('x04',push={'Dress':[([10,53],.02,.05)]})
w('037',push={'Dress':[([22,51,56,57,58],.016,.016),([26,47,198,199,201,202],.024,.024),([23,35],.018,.018)]});w('004',push={'Dress':[([11,44],0,.07)]})
also('030','gone',{'Dress':[*range(83,101)]});also('030','hard',{'Dress':[9]});w('030',crop={'Dress':[(.93,[23])]})
W['CD_106'].pop('flatuv',0);W['CD_106']['over']={'Dress':{i:.008 for i in range(81,157) if i not in(131,132)}}   # every scale over its painted shade
whole('106x',{'Dress':[56,58,60,62,47,45,43,41]});also('106x','gone',{'Dress':[29,31,33,35,37,39,64,66,68,70,72,74]});W['CD_106x']['leave']['Dress']=[i for i in W['CD_106x']['leave']['Dress'] if i not in W['CD_106x']['gone']['Dress']]   # the chain of plates ends where the lap begins
whole('x06',{'Dress':[3,4]});W['CD_x06'].update(hem=.2,push={'Dress':[([3,4],.004,.05)]})   # the hip plates whole over the robe
whole('126',{'Dress':[7,*range(14,23),*range(31,38)]});W['CD_126'].update(push={'Dress':[([7,*range(14,23),*range(31,38)],.01,.03)]})   # the brush case
whole('049',{'Dress':[7,57]})
whole('113w',{'Dress':[9]});whole('113',{'Keep':[2]})   # the ribbed strap in one line over the belt
W['CD_049']['panel']={'Dress':{(0,):('cut',.74,.965,.025,.27,-.014)}}
W['CD_109']['cut']={'Dress':{(4,):(.76,1.0,.26)}};W['CD_109']['slide']={'Dress':{(18,19,20,21,22,23):(.78,.98,.10,9,.085)}}   # the whole front panel ends over the lap, its three tabs on it
also('113','noapron',{'Keep':[2]});also('113w','noapron',{'Dress':[9]});w('113',loose=(.075,.03),hem=.40)
whole('012',{'Dress':[7,8,9,10,15]});also('012','but',{'Dress':[2]});also('012','leave',{'Dress':[2]});w('012',hem=.2)   # the cape falls beside the leg instead of round it, the flaps at the hip stay whole
w('113',hem=.2);also('113','lose',{'Body':[(3,-91,271,.24,.9),(4,-91,271,.24,.9)]})   # the calves inside the long skirt, never seen
w('030',dye={'Dress':[(1,(-.2,.2),(.60,1.0),(0,.2),(.2,.8,0),40)]})   # the light lining of the skirt showed as a star at the inner thigh
P_=[1,2,3,*range(8,14),*range(17,65)];w('020',crop={'Base':[(.70,[0])]});whole('020',{'Base':[0]});also('020','noapron',{'Base':[0]});whole('020',{'Base':P_});also('020','noapron',{'Base':P_});also('020','gone',{'Base':[4,5,6,7,14,15,16]})   # the tabs, their studs and the gold fringe as they are, the long panel under them ends over the lap
P_=[3,5,7,*range(13,19),*range(19,67)];W['CD_020y'].update(cut={'Keep':{(1,):(.71,1.05,.09)}},crop={'Keep':[(.72,[2])]},push={'Keep':[([2,3,5,7,*range(13,67)],.004,.02)]});whole('020y',{'Keep':[2]});also('020y','noapron',{'Keep':[2]});whole('020y',{'Keep':P_});also('020y','gone',{'Keep':[4,6,8,9,10,11,12]})
lap('091y',{'Dress':[13]},slide={'Dress':{(13,):(.75,1.08,.03,9,.0)}})   # the sash passes over the belt in one piece
W['CD_145']['panel']={'Dress':{(0,):('cut',.74,.90,.015,.093,-.006)}};W['CD_050']['panel']={'Dress':{(1,):('cut',.72,.965,.0,.082,-.002)}};w('145',hem=.2);w('050y',hem=.2)   # the panel with its own picture, cut straight
W['CD_093']['front']['Dress__Mat_Dress']={(38,):(.78,.05,1.02,.07)};whole('093',{'Dress':[62,149,119,59,60]});w('093',push={'Dress':[([59,60],.012,.035),([62,149,119],.035,.035)]})   # ring, rope and the two small tabs lie on the raised front, as on the normal outfit
W['CD_095']['slide']={'Dress':{(17,):(.765,.98,.05,9,.0)}}   # flatter over the lap: the horn of the saddle came through it
whole('052y',{'Dress__Mat_Dress':[0]})   # its folds were pressed flat and torn
w('102',panel={'Dress':{(0,):('cut',.70,.90,.0,.088,-.004)}})   # white cloth between the coat's fronts, under the sash
W['CD_108']['front']['Dress__Mat_Dress'].pop((0,));w('108',push={'Dress__Mat_Dress':[([4],.041,.036),([7],.0,.052)]})   # the apron lies on the robe, not in it
d=W['CD_024'];d.pop('cut');d.update(but={},front={},hem=.2,panel={'Dress__Mat_Dress':{(1,):('cut',.72,.97,.0,.13)}},lose={'Dress__Mat_Dress':[(1,-91,70,0,.82,1)],'DressA':[(0,-91,70,0,.82,1)]})   # laid round the right leg to the shin; slit on the left, as it is
whole('020y',{'Dress':[3,10]})   # the end of the sash with its fringe
W['CD_102']['panel']={'Dress':{(0,):('cut',.70,.97,.0,.06,-.012)}};also('012','rest',{'Dress':[0,1,11],'TransA':[*range(20)]})   # the staff and the lattice over the back are above the saddle as they are
whole('032',{'Dress':[3]});whole('145',{'Dress':[13,14]});whole('050y',{'Dress':[5,6]});whole('024',{'Dress':[4,5,6,11]})   # the end of the sash, hip plates, the golden armour, the braided belt with its tassel
also('109','over',{'Keep':{0:.012}});w('052y',push={'Dress__Mat_Dress':[([0],.0,.04)]})   # the trousers over what is under them, the overskirt clear of the skirt
W['CD_107']['gone']['PartsA']=[9,10,11,12,13,14,27,28,29,30,31,42,46,47]   # the chains end above the lap: their lower ends hung loose inside the leg
T_=[57,58,62,72,74,76,77,80,81,89,90,91,94,99,100,101,102,105,106,109,110];whole('048y',{'Dress':T_});w('048y',one={'Dress':[(T_,.03)]});W['CD_048y']['gone']['Dress']=[74,77,81];w('094',push={'Dress':[([46],-.012,-.02)]})   # three tassels with their knots, the disc on the belt behind
w('119',stick={'Dress':[(191,203),(194,203),(197,193)]})   # three points of the hem at the right knee had strayed up the leg
w('050',even={'Dress':[([1],None),([4,5,14,19],('as',.012))]});w('102',even={'Dress':[([0],None)]});w('113w',even={'Dress':[([0],None),([1],('as',.003))]});w('113',even={'Keep':[([0],None),([1],('as',.003))]})   # hems that were ragged: one even line
w('119',even={'Dress':[([0,18],None),([2],('as',.003))]},stick={'Dress':[(191,203),(194,203),(197,193),(207,202)]},dye={'Dress':[((371,413,415,424,2812,2785,2815,2816),(.068,.568))]});w('010x',even={'Dress':[([0],None),([11],None)]});w('042y',even={'Dress':[([2,17],None),([5],None)]});w('030',even={'Dress':[([1],None),([17],('as',.012))]})
w('010x',dye={'Dress':[(0,(-.27,.27),(.66,.95),(-.05,.2),(.16,.597),75)]});W['CD_102']['panel']={'Dress':{(0,):('cut',.70,.97,.0,.09,-.012)}};also('102','gone',{'Dress':[3]});W['CD_102'].pop('level');W['CD_049']['panel']={'Dress':{(0,):('cut',.74,.965,.025,.17,-.014)}}   # white lining blue at the slit; the inner rear panel, of which only scraps showed; a narrower apron
W['CD_108']['push']={'Dress__Mat_Dress':[([4],.032,.036),([7],.0,.052)]};W['CD_108']['front']={'Dress__Mat_Dress':{(4,):(.80,.1,.99,.07)}}
W['CD_010']['gone']['Dress']+=[87];W['CD_010']['leave']['Dress'].remove(87)
W['CD_052y']['slide']={'Dress':{(12,):(.72,.985,.05,9,0.)}};w('052y',push={'Dress__Mat_Dress':[([0],0.,.06,(1.0,.82))]})
w('006',push={'Dress':[([28,27,26],.03,.03)]})
W['CD_106x']['level']={'Dress':{1:.44,2:.44}};w('106x',even={'Dress':[([1],None),([2],None)]})
w('106',glue={'Dress':[([81, 82, 83, 84, 86, 87, 90, 95, 96, 99, 100, 102, 107, 108, 112, 114, 115, 117, 120, 122, 123, 124, 129, 130, 135, 137, 138, 141, 142, 147, 148, 149, 152, 154, 155, 156],[0])]})   # the scales that lie flat on the coat behind the thigh stood off it
T_=[102,183,99,181,56,179,97,177,95,175,52,173,33,171,91,169,50,167,49,165,89,163,47,161,45,160,87,158,85,156,43,154,42,152,83,150,41,148,39,146,126,143,37,142,80,141,81,144,38,145,147,40,82,149,32,151,84,153,86,155,44,157,46,159,88,162,48,164,166,90,51,168,170,92,93,172,174,53,176,54,98,178,57,180,100,182,105,185,59,187,109,189,61,191,63,193,112,195,113,197,65,199,115,201,68,203,117,205,70,208,72,210,120,212,121,214,36,216,123,218,76,220,78,222,124,223,125,226,79,225,127,224,77,221,75,219,122,217,74,215,213,73,119,211,209,118,71,207,206,69,116,204,67,202,66,200,114,198,196,35,64,194,192,111,110,190,60,188,186,106,184,104];w('091y',glue={'Dress':[(T_,[0],'hang')]},kept={'Dress':T_})   # the fringe of the olive cloth is back, all of it, on its hem
del W['CD_005']['rest'];w('005',push={'Dress':[([*range(15,26),30,*range(59,76),*range(78,146),150,151,152,157,158],.008,.008)]})   # the belt stood off behind: the cloth sits in front of the saddle's back, now the belt with it
W['CD_x06']['lose']={'Keep':[(0,115,270,0,.52)]}
also('020','gone',{'Dress':[1]});W['CD_020']['lose']={'Dress':[(11,-180,180,0,.80)]}   # the end of the sash lay under the thigh
w('x07',lose={'Dress':[(0,105,270,0,.36),(0,-90,-20,0,.36)]})   # the long petals behind and inside crumpled round the calf
B_=[*range(149,162),164,166,167,*range(169,185)];a_=[149,150,151,153,154,155,156,157,174,176,177,178,180,182,183,184];w('037',gone={'Dress':[20]+[b for b in B_ if b not in a_]},glue={'Dress':[(a_,[2],'hang',.85)]});also('037','leave',{'Dress':a_})   # the ruffle under the hem: its tabs keep their shape, those that still find room
d=W['CD_024'];[d.pop(k,0) for k in('lose','panel','hem','shut','bend','knee')];d['asis']=dict(h=.66,inner=.05,outer=.13,deep=True);[d[k]['Dress'].append(10) for k in('still','rest','leave')]   # the slit skirt stays as designed, open at the left leg; only its front ends above the pommel
w('109',dome={'Dress':[([4,18,19,20,21,22,23],.05)]})   # the front of the coat lies over the thighs, no longer in them
def short(m,h=((0,.74),(35,.62),(60,.50),(100,.54),(140,.78),(160,.83),(180,.83)),only=None,top=.95,trim=.05,deep=True,keep=(),relax=0,**k):
    """the whole skirt becomes a shorter one that ends at the knee, above the pommel in front and above the highest saddle back (wyvern) behind (wrap.arched, around): its apron, trim, picture and folds stay as they are"""
    d=W.setdefault('CD_'+m,{});[d.pop(x,0) for x in 'panel level lose hem shut bend knee cut slide front even oneside noapron crop close arch dome'.split() if x not in keep];a=dict(h=[*h],inner=.6,outer=.7,around=True,top=top,trim=trim,deep=deep,relax=relax,**k);d['asis']={**a,'only':only} if only else a
short('049',h=((0,.72),(35,.62),(60,.50),(100,.54),(140,.78),(160,.83),(180,.83)),only={'Dress':[0]})
for m_ in '010x 031 033y 048y 104 106 142 164'.split():short(m_)
W['CD_050']['gone']['Dress']+=[4,5];short('050')   # the big rings at the hips stay left out
short('030',((0,.76),(35,.64),(60,.54),(100,.58),(140,.78),(160,.83),(180,.83)),only={'Dress':[1]},more=[dict(only={'Dress':[19]},h=.78,inner=.2,outer=.3,top=1.0,flat=True),dict(only={'Dress':[23]},h=[(0,.6),(120,.8),(140,.84),(180,.84)],inner=.6,outer=.7,around=True,top=1.0,trim=.05,deep=True)])
B_=[*range(149,162),164,166,167,*range(169,185)];short('037',keep=('slide','cut','noapron'));W['CD_037'].update(gone={'Dress':[20]},glue={'Dress':[(B_,[2],'sewn',.85)]});also('037','leave',{'Dress':B_})
T_=[49,165,89,163,47,161,45,160,87,158,85,156,43,154,42,152,83,150,41,148,39,146,126,143,37,142,80,141,81,144,38,145,147,40,82,149,32,151,84,153,86,155,44,157,46,159,88,162,48,164,166,90,51,168,170,92,93,172,112,195,113,197,65,199,115,201,68,203,117,205,70,208,72,210,120,212,121,214,36,216,123,218,76,220,78,222,124,223,125,226,79,225,127,224,77,221,75,219,122,217,74,215,213,73,119,211,209,118,71,207,206,69,116,204,67,202]
W['CD_091y'].update(kept={'Dress':T_},glue={'Dress':[(T_,[0],'sewn')]},gone={'Dress':[102,183,99,181,56,179,97,177,95,175,52,173,33,171,91,169,50,167,174,53,176,54,98,178,57,180,100,182,105,185,59,187,109,189,61,191,63,193,66,200,114,198,196,35,64,194,192,111,110,190,60,188,186,106,184,104]});short('091y',h=((0,.70),(8,.68),(22,.40),(70,.33),(100,.40),(140,.78),(160,.83),(180,.83)),keep=('slide','noapron'))   # its model has no knees: the hem covers them; no fringe over the pommel and the saddle's back
W['CD_037']['slide']={'Dress':{(4,):(.80,1.0,.05)}};W['CD_037']['cut']={'Dress':{(5,35,23):(.77,.93,.05,9,.016)}}
def back(m,h=.83,**k):
    """a skirt that stays as designed and hung into the wyvern's high saddle: its hem behind the hip rises above the saddle's back (wrap.arched, around)"""
    d=W.setdefault('CD_'+m,{});a=dict(d.get('asis') or {});a['more']=[*a.get('more',[]),dict(h=[(0,0),(95,0),(135,h-.05),(160,h),(180,h)],inner=.6,outer=.7,around=True,top=.97,trim=.04,deep=True,**k)];d['asis']=a
for m_ in '035 043 095'.split():back(m_)
back('046',h=.87);short('028',((0,.74),(35,.62),(60,.55),(100,.62),(140,.80),(160,.84),(180,.84)),only={'Dress':[0]},top=1.02);back('136',h=.90,only={'Dress':[11]});W['CD_136']['gone']={'Dress':[33,55,116]}   # its tassel hung inside the saddle and came out as loose beads
A_=dict(inner=.6,outer=.7,around=True,trim=.04,deep=True);W['CD_035y']['asis']=dict(A_,front=True,h=[(0,0),(95,0),(135,.78),(160,.83),(180,.83)],top=.97)
W['CD_051y']['arch']=dict(A_,ids={'CD_051y_Keep__Mat_Dress':[0,1]},cloth={'CD_051y_Keep__Mat_Dress':[0,1]},h=[(0,0),(110,0),(145,.88),(160,.93),(180,.93)],top=1.08)
short('093');short('019y',((0,.74),(35,.66),(60,.58),(100,.56),(140,.78),(160,.83),(180,.83)))
W['CD_136']['asis']['more']+=[dict(only={'Dress':[0,3,7]},h=[(0,0),(110,0),(145,.80),(160,.86),(180,.86)],inner=.6,outer=.7,around=True,top=1.06,trim=.02)]
W['CD_133']['asis']=dict(inner=.05,outer=.10,h=.90,only={'Dress':[11]});W['CD_020']['slide']={'Base':{(0,):(.92,1.0,.03)}}   # their front panels came out of the ostrich's pommel
for m_ in '104 033y 010x 048y 093 019y 106 028'.split():W['CD_'+m_]['asis']['relax']=8
W['CD_031']['asis']['relax']=3;W['CD_142']['glue']={'Dress':[([9],[4],'sewn')]};W['CD_093']['glue']={'Dress':[([8],[2],'sewn')]}   # scabbards stay straight
W['CD_020']['gone']['Base']+=[*range(17,65)];W['CD_020']['even']={'Dress':[([3],None)]}   # the gold threads at the front panel's old end hung in the air
W['CD_133']['asis']=dict(inner=.05,outer=.12,h=.88,only={'Dress':[11,44]},flat=True);W['CD_035y']['asis'].update(only={'Dress':[8,64]},relax=4)
W['CD_093'].pop('glue');G_=[8,25,37,48,49,77,78,79,126,127]
for k_ in('still','rest','soft'):W['CD_093'][k_]['Dress']=[*W['CD_093'][k_]['Dress'],*G_]   # the dagger, its strap and the belt's shells keep their shape
short('019y',((0,0),(40,0),(62,.55),(100,.56),(140,.78),(160,.83),(180,.83)));W['CD_019y']['front']={'Dress':{(1,):(.74,.06,1.0,.06,False,(.12,.2))}};W['CD_019y']['asis']['relax']=8
W['CD_136']['asis']['more'][-1].update(h=[(0,0),(135,0),(155,.84),(180,.84)],top=1.02,only={'Dress':[7,3]})
# only the skirt itself gives way, below the belt: sashes, ruffles, scales and chains above it end high enough and stay as they are
short('104',only={'Dress':[2]},relax=6,top=.97);short('106',top=[(0,.82),(100,.80),(135,.93),(180,.97)])
short('010x',relax=8,top=[(0,.90),(60,.84),(110,.84),(140,.94),(180,.95)]);short('048y',relax=8,top=[(0,.90),(60,.82),(110,.82),(140,.94),(180,.95)])
short('031',only={'Dress':[2]},relax=3);W['CD_031']['slide']={'Dress':{(1,):(.78,.97,.03)}}
short('142',only={'Keep':[0]},more=[dict(only={'Dress':[0,4]},h=.78,inner=.06,outer=.17,top=.97)]);W['CD_142'].pop('glue')
short('033y',only={'Dress':[0]},relax=8)
short('049',((0,.72),(35,.62),(60,.50),(100,.54),(140,.78),(160,.83),(180,.83)),only={'Dress':[0]},top=[(0,.92),(60,.84),(110,.84),(140,.95),(180,.95)])
S_=dict(relax=6,top=[(0,.92),(60,.84),(110,.84),(140,.95),(180,.95)],keep=('slide','cut','front','noapron','panel'))   # these looked like boxy trousers laid round the legs: now the skirt they are
for m_ in '005 006 020 026y 037 106x 107 108 x06'.split():short(m_,**S_)
short('119',((0,.74),(30,.56),(55,.34),(100,.38),(140,.70),(160,.83),(180,.83)),**S_)   # it has no knees: the hem covers them
for m_ in '005'.split():W['CD_'+m_]['asis']['front']=True
W['CD_119'].setdefault('gone',{}).setdefault('Dress',[]);W['CD_119']['gone']['Dress']=[*W['CD_119']['gone']['Dress'],2]   # its lining came through the skirt
W['CD_107']['asis']['relax']=0;W['CD_010x']['still']['Dress']=[*W['CD_010x']['still']['Dress'],14,80]   # the long tassel keeps its medallion
H_=lambda a,b,c,d,e=.78,f=.83,g=.83:[(0,a),(35,b),(60,c),(100,d),(140,e),(160,f),(180,g)]
for m_,h_ in(('x06',H_(.80,.70,.54,.54)),('049',H_(.72,.55,.46,.52)),('104',H_(.74,.66,.50,.54)),('093',[(0,.74),(35,.62),(60,.50),(100,.54),(135,.62),(160,.74),(180,.80)])):W['CD_'+m_]['asis']['h']=h_
short('052y',((0,.74),(35,.60),(60,.46),(100,.50),(140,.78),(160,.83),(180,.83)),**S_);W['CD_091y']['asis']['top']=[(0,.90),(60,.80),(110,.80),(140,.95),(180,.95)]
W['CD_037'].pop('glue',0);W['CD_037']['gone']={'Dress':[20,*B_]}   # its ruffle's stiff tabs stood out like spikes on a shorter hem
W['CD_007']['narrow']=(.60,.085,.10)   # its flared train went through the ostrich's wings: it falls closer to the leg, as long as before
short('024y',((0,.74),(35,.60),(60,.46),(100,.50),(140,.78),(160,.83),(180,.83)),relax=6,top=[(0,.92),(60,.84),(110,.84),(140,.95),(180,.95)],keep=('cut','noapron','front'))
W['CD_091y']['narrow']=(.85,.12,.15);W['CD_050y']['depth']=.05   # drawn in, out of the ostrich's shields; the lining no longer comes through the left leg
W['CD_119']={'gone': {'PartsA': [*range(60)], 'Dress': [18]}, 'shut': (40, 40), 'bend': (96, 132), 'knee': 0.32, 'stick': {'Dress': [(191, 203), (194, 203), (197, 193), (207, 202)]}, 'even': {'Dress': [([0, 18], None), ([2], ('as', 0.003))]}, 'dye': {'Dress': [((371, 413, 415, 424, 2812, 2785, 2815, 2816), (0.068, 0.568))]}}   # no leg above the boot in this model: the cloth goes round each leg again, a whole skirt showed the gap
W['CD_049']['asis']['h']=[(0,.76),(12,.64),(34,.38),(70,.34),(100,.37),(140,.76),(160,.83),(180,.83)];W['CD_049']['narrow']=(.85,.12,.35)   # no thigh in this model either: the hem covers the knee and the skirt falls close to the legs
short('x07',[(0,0),(180,0)],relax=0,top=[(0,.92),(180,.95)],trim=.2,keep=('noapron',));W['CD_x07'].update(lose={'Dress':[(0,98,262,0,.92)]},gone={'Dress':[23,24]},narrow=(.88,.14,.35))   # its skirt of petals as it is, falling closer to the legs, without the half behind the hip and the bow's long ends that lay in the saddle

W['CD_102'].pop('panel')   # the white cloth between the legs as it is: the piece cut out of it was ragged beside the sash
# Two versions (owner, 2026-12-26: "THE LOWER BODY SHOULD MATCH THE UPPER BODY IN DESIGN AND QUALITY"). gown(): the outfit's own skirt, robe or coat at its full length with all its ornaments. Nothing of it
# is pressed together: it only gets a straight riding slit in front (settle.slit), for the pommel and the mount's neck, and falls a little closer to the leg (narrow). tab: the narrow panel down the middle
# with what is sewn on it, it stays in one piece. The ostrich's wings lie along the rider's legs and a gown would always go through them: for its classes the version above stays (NEAR, built with
# RIDER=near; native12/rider_outfits.py gives it to them). whole: without the settings of the shorter version
import copy as copy_,os
NEAR={}
def gown(m,r=.18,f=.7,whole=True,keep=(),tab={},panel=None,but={},h=((.90,.02),(.80,.05),(.2,.10)),beads=False,wide=0):
    """tab {shape: {pieces: (height it ends at, belt, how far it leans out)}}: a panel of its own down the front goes up as it is until it ends above the saddle's horn (wrap.slides). panel (height, belt, out, half
    width): the same for one that is part of the skirt (wrap.panels), the slit begins under its hem, wide: half as wide"""
    d=W.setdefault('CD_'+m,{});NEAR['CD_'+m]=copy_.deepcopy(d)
    if whole:k_={x:d[x] for x in('whole','clear','capes','onto','gone','still','rest','soft','hard','one','leave') if x in d and (x!='gone' or not d[x])};d.clear();d.update(k_)   # but for what they say about the cape, and about ornaments that keep their shape and place
    short(m,[(0,0),(180,0)],relax=0,keep=('noapron',*keep));d['narrow']=(.88,r,f);but={k:[*v] for k,v in but.items()}
    if tab:d['slide']=tab;d['leave']={k:sorted({*(d.get('leave') or {}).get(k,[]),*[i_ for t_ in v for i_ in t_]}) for k,v in tab.items()};[but.setdefault(s_,[]).extend(i_) for s_,x_ in tab.items() for i_ in x_]
    if panel:h_,top_,o_,w_,*p_=panel;d['panel']={'Dress':{tuple(p_ or [0]):('slide',h_,top_,o_,w_)}};h=((h_,0),(h_-.002,wide or w_+.01),(.2,max(.11,wide+.01)))
    d['slit']=dict(h=[*h],but=but,beads=beads);d['side'],d['most']=.6,.012   # behind the hip it sits as the normal outfit does: pressed off the saddle, belts, tassels, daggers and fur lost their shape and the hip had a dent
T_=(.74,1.0,.03);TAB={'020':{'Base':{tuple(range(65)):T_}},'020y':{'Keep':{(1,):T_,tuple(range(2,67)):T_}},'026y':{'Dress':{(4,):(.74,.95,.03)}},'030':{'Dress':{(19,*range(83,101)):(.76,1.0,.03)}},'106x':{'Dress':{(76,77):T_}},'052y':{'Dress':{(12,):T_}},
 '050':{'Dress':{(3,21):(.74,.92,.03)}},'037':{'Dress':{(4,):T_,(5,22,23,25,26,30,33,35,37,40,47,51,53,56,57,58,131,132,133,134,135,165,168,188,191,192,195,198,199,201,202):(.80,1.0,.045)}},'025y':{'Dress':{(1,):T_}},
 '005':{'Dress':{(3,):(.68,.98,.05)}},'309b':{'Dress':{(0,):(.70,1.0,.03)}},'129':{'Dress':{(12,):T_}},'091y':{'Dress':{(13,):T_}}}
PAN={'048y':(.74,.97,.03,.06),'145':(.74,.93,.03,.09),'005x':(.74,.97,.03,.09,1),'031':(.74,.95,.03,.10,1)};BUT={'025y':{'Dress':[13]},'005x':{'Dress':[0]},'026y':{'Dress':[15,16,55,56,76,113,114,115]}}
SLIT={'030':((.93,.05),(.80,.08),(.2,.10)),'104':((.90,.04),(.80,.09),(.2,.10)),'093':((.90,.03),(.80,.08),(.2,.12))}
for m_ in '005 005x 006 020 020y 025y 026y 028y 030 031 032 033y 037 048y 050 050y 052y 091 091y 093 103 104 106 106x 108 129 142 145 164 309b 010 010x x06'.split():
    gown(m_,tab=TAB.get(m_,{}),panel=PAN.get(m_),but=BUT.get(m_,{}),beads=m_[:3]=='010',wide=.13 if m_=='145' else 0,**({'h':SLIT[m_]} if m_ in SLIT else {}))
TAB.update({'003':{'PartsA':{(2,):T_}},'042y':{'Dress':{(23,):T_}},'031y':{'Dress':{(4,):T_}},'100':{'Dress':{(20,):T_}},'107':{'Dress_Keep':{(1,2,3,4,5,6,7):T_}},'002':{'Keep':{(1,):T_}},'095':{'Dress':{(17,):T_}},'101':{'Dress':{(20,):T_,(25,):T_}},'109':{'Dress':{(20,):T_}},'135':{'Dress':{(39,):T_}},
 '102':{'Dress':{(7,14):(.74,1.12,.03)}}});PAN.update({'131':(.74,.97,.03,.10,1),'090y':(.72,.97,.03,.055,1)})
BUT.update({'042':{'Dress':[17]},'095':{'Dress':[39]},'004':{'Dress':[10]},'109':{'Dress':[16]},'135':{'Dress':[26]},'126':{'Dress':[0]},'087':{'Dress':[0]}})
for m_ in '002 003 004 012 019y 025 031y 033 042 042y 046 047 049 051 051y 052 087 090y 094 095 100 101 102 107 109 113 113w 115 119 126 131 135 136 141'.split():gown(m_,tab=TAB.get(m_,{}),panel=PAN.get(m_),but=BUT.get(m_,{}))
W['CD_119']['gone']={'PartsA':[*range(60)]};W['CD_004']['gone']={'PartsA':[*range(20)]}   # the sword at the hip stood in the saddle
for m_,x_ in(('003',{'PartsA':{(2,):(.76,.05,1.02,.07)}}),('126',{'Dress':{(0,):(.76,.05,1.0,.03)}})):W['CD_'+m_].pop('slide',0);W['CD_'+m_]['front']=x_;W['CD_'+m_]['asis']['front']=True   # their panel passes under the belt up to the chest: shortened in one piece (wrap.fronts)
W['CD_102'].update(gone={'Dress':[3]},noboots=True);W['CD_102']['slit']['h']=[(.86,.0),(.80,.04),(.2,.10)]
for m_ in('102','103'):W['CD_'+m_]['asis']['h']=[(0,-.2),(180,-.2)]   # the robe reaches the ground
if os.environ.get('RIDER')!='near':
    import rideredit;[rideredit.MATRICES.pop('CD_'+m_,0) for m_ in('102','103')]   # their hem keeps its own joints: given to the legs it broke apart
# A sash down the front that hangs from the belt, shortened in one piece with its hem, its fringe and its picture (wrap.apron: height it ends at, how far it leans out, belt, hem). ONTOP: it moves with the skirt under it, just in front of it (peplum.ontop)
ONTOP={'030':{'Dress':{(19,*range(83,101)):(.70,.01,1.0,.10)}},
 '005':{'Dress':{(3,32,34,36,38,40,43,45,46,49,50,52,54,56,58):(.72,.01,1.04,.06)}},
 '020':{'Base':{tuple(range(65)):(.74,.01,1.0,.05)}},
 '020y':{'Keep':{tuple(range(1,67)):(.74,.01,1.0,.05)}},
 '037':{'Dress':{(4,5,22,23,25,26,30,33,35,37,40,47,51,53,56,57,58,131,132,133,134,135,165,168,188,191,192,195,198,199,201,202):(.76,.01,1.0,.05)}},
 '050':{'Dress':{(3,21):(.74,.01,.95,.04)}},
 '052y':{'Dress':{(12,):(.74,.01,1.0,.05)}},
 '091y':{'Dress':{(13,):(.74,.01,1.02,.05)}},
 '107':{'Dress_Keep':{(1,2,3,4,5,6,7):(.74,.01,1.0,.06)}},
 '100':{'Dress':{(20,):(.74,.01,1.0,.05)}},
 '129':{'Dress':{(12,):(.74,.01,1.0,.05)}},
 '002':{'Keep':{(1,):(.74,.01,1.0,.05)}},
 '135':{'Dress':{(39,):(.74,.01,1.0,.05)}},
 '042y':{'Dress':{(23,):(.74,.01,1.02,.05)}}}
SASH={**ONTOP,'025y':{'Dress':{(1,):(.74,.05,1.0,.05)}},
 '031y':{'Dress':{(4,):(.74,.05,1.0,.05)}},
 '101':{'Dress':{(20,):(.74,.05,1.0,.05),(25,):(.72,.05,1.02,.04)}},
 '309b':{'Dress':{(0,):(.70,.05,1.0,.05)}},'102':{'Dress':{(7,14):(.72,.05,.98,.06,False,None,.5)}}}
for m_,x_ in SASH.items():
    d=W['CD_'+m_];d.pop('slide',0);d['front']=x_;d['asis']['front']=True
    if m_ in ONTOP:d['ontop']={k_:([i_ for t_ in v_ for i_ in t_],.012,(.25 if m_=='030' else .12),min(t_[2] for t_ in v_.values())) for k_,v_ in x_.items()}
gown('x04',whole=False);gown('024y',.14,.35,whole=False,keep=('cut','slide','front','panel'),but={'Dress':[0,10,11],'Keep':[0]})
for m_ in '050y 091y 103 113 024y 005x'.split():W['CD_'+m_]['narrow']=(.88,.24,.95)   # drawn in to the leg their heel came through the cloth
for m_ in('004','x04'):W['CD_'+m_]['drop']=.14   # the cape hangs down beside the saddle
W['CD_010x']['slit']['left']=[(.2,.14),(.60,.10),(.70,.09),(.80,.09),(.8001,0)];W['CD_104']['slit']['left']=[(.2,.12),(.60,.10),(.88,.09),(.8801,0)]   # up to the slit they have on the left thigh: a strip was left between the two
W['CD_090y']['panel']={'Dress':{(1,):('slide',.74,.97,.06,.055,.012)}};W['CD_090y']['slit'].update(h=[(.93,.03),(.88,.05),(.80,.06),(.2,.10)],moved=True)   # its panel with the point, higher up; what it hung on goes
# The end of a sash slides up whole (sash.py): {outfit: (height it ends at, top of the visible part[, gap])} and how wide the slit is behind it. It takes the place of SASH where the pattern or the fringe was squeezed
SLIDE={'005':(.74,1.05),'030':(.74,1.0),'050':(.74,.89),'052y':(.76,1.0),'091y':(.74,1.10),'101':(.74,.95),'107':(.74,1.06),'309b':(.74,1.05),'042y':(.74,1.04)}   # the top edge ends behind the belt or the buckle
SW={'005':.07,'030':.08,'050':.04,'052y':.05,'091y':.025,'101':.05,'309b':.03,'042y':.07}
for m_,x_ in SLIDE.items():
    d=W['CD_'+m_];d.pop('front',0);d.pop('ontop',0);d['asis'].pop('front',0);d['sash']={k_:{t_:x_ for t_ in v_} for k_,v_ in SASH[m_].items()};d.setdefault('leave',{});b_=d['slit'].setdefault('but',{})
    for k_,v_ in d['sash'].items():n_=[i_ for t_ in v_ for i_ in t_];d['leave'][k_]=sorted({*d['leave'].get(k_,[]),*n_});b_[k_]=[*b_.get(k_,[]),*n_]
    if m_ in SW:d['slit']['h']=[(.93,SW[m_]*.6),(.88,SW[m_]),(.80,max(SW[m_],.06)),(.2,.10)]
d=W['CD_102'];d.pop('front',0);d.pop('ontop',0);d['asis'].pop('front',0);d['gone']['Dress']=[3,7,14]   # its strap below the pendant goes: long, thin and with a wide end, it became a lump over the saddle
d=W['CD_026y'];d['leave']['Dress']+=[29];d['slit']['but']['Dress']+=[29];d['slide']={'Dress':{(4,):(.78,.95,.03)}}   # the tails of its knot hang in front of the saddle's horn as they are
W['CD_093']['slit']['left']=[(.2,.20),(.60,.18),(.80,.14),(.86,.10),(.8601,0)];W['CD_012']['slit']['h']=[(.79,.0),(.775,.088),(.60,.095),(.2,.11)]   # their front panel ends in a line: a pointed strip of it was left
for m_ in('048y','031y'):W['CD_'+m_]['most']=0.
# Ten of the other 31 failed the critics for the same reasons (fur, coats, belts and hems pressed off the saddle or cut): they stay as designed too, with a slit where the front met the saddle's horn
for m_ in '007 024 028 035 041 043 054y 097y 133 046y'.split():gown(m_)
W['CD_043']['most']=.035   # its fur lay in the saddle's back by itself
W['CD_046y'].pop('noapron',0);W['CD_046y'].setdefault('leave',{})['Acc']=[7,9];W['CD_046y']['slit']['but'].setdefault('Acc',[]).extend([7,9])
W['CD_024']['slit']['left']=[(.2,.14),(.70,.12),(.80,.10),(.8001,0)]
# The three capes that are too long for a high saddle: the emblem on the back keeps its size, only the plain cloth below it gets shorter
W['CD_024'].update(whole=False,drop=.04,capes={'PartsA':{0:(.86,1.25,.3,.9)}})
for m_ in('004','x04'):W['CD_'+m_]['capes']={'Dress':{0:(.92,1.15,.12,.85)}}
# The slit begins where the lap meets the pommel. From the belt on it was open above the saddle too: a square gap one could look through (critics, second round)
import numpy as np_
for m_,d in W.items():
    if 'slit' in d and 'panel' not in d and d['slit']['h'][0][0]>.73:
        h_=sorted(d['slit']['h']);f_=lambda y:float(np_.interp(y,*zip(*h_)));d['slit']['h']=[(.73,.0),(.715,max(f_(.715),.055)),*[x_ for x_ in h_[::-1] if x_[0]<.70]]
W['CD_012']['slit']['h']=[(.73,.0),(.715,.088),(.60,.095),(.2,.11)];W['CD_145'].pop('panel');W['CD_145']['slit']['h']=[(.73,0),(.715,.13),(.2,.14)]
W['CD_051y']['most']=0.   # the cord came off its tassel
W['CD_004']['gone']['Dress']=[15,54]   # the strap of the sword that is not there, and its stud
for m_ in('052','100','101','309b'):W['CD_'+m_]['slit']['h']=[(.68,0),(.665,.06),(.2,.11)]   # a corner of it still showed above the pommel
W['CD_050'].setdefault('gone',{}).setdefault('Dress',[]);W['CD_050']['gone']['Dress']=[*W['CD_050']['gone']['Dress'],14,59,63]   # the ornaments on the part of the hem that the slit takes away
W['CD_090y'].setdefault('gone',{})['Dress']=[46,48,49];W['CD_090y']['room']=True   # the tassels at the slit: their points are the room for the panel's new edge
for m_ in '020 025y 030 037 047 049 050y 051 052y 091 095 102 113 113w 115'.split():W['CD_'+m_]['deep']=[(.86,.07),(.93,.0)]   # plain robes: low behind the hip it makes room for the wyvern saddle's back; where belts, fur, tassels or frames hang there it bent them
# After the third round of critics
for m_ in W:
    d=W[m_]
    if 'slit' in d and d['slit']['h'][:1]==[(.73,.0)] and m_ not in('CD_012','CD_145'):x_=d['slit']['h'][1][1];d['slit']['h']=[(.745,.0),(.738,.5*x_),(.725,.8*x_),(.69,1.05*x_),*d['slit']['h'][2:]]   # the slit begins as an arch round the pommel, not as a step
for m_ in('052','100','101','309b'):W['CD_'+m_]['slit']['h']=[(.70,0),(.69,.03),(.675,.05),(.64,.065),(.2,.11)]
d=W['CD_133'];d.pop('narrow');d.update(most=0.,side=0.);d.setdefault('leave',{}).setdefault('Dress',[]).extend(range(60,400))   # trousers: only the front panel changes; the end of its chain hung free behind the hip
W['CD_028']['slit']['but']={'Dress':[5]}   # trousers
W['CD_133']['slit']['beads']=True
W['CD_007']['slit']['cut']=[1,66,93,106,108,113,114,115,117]   # flowers and leaves on the part of the skirt that the slit takes away
W['CD_106']['most']=0.
W['CD_145']['slit']['h']=[(.745,0),(.735,.07),(.72,.11),(.69,.13),(.2,.14)]
for m_,p_ in {'037':{'Dress':{(4,):(.80,1.02)}},'020':{'Base':{(0,):(.78,1.0),(1,):(.80,1.03,.024),(2,3):(.80,1.03,.02)}}}.items():d=W['CD_'+m_];d.pop('front');d.pop('ontop',0);d['sash']=p_
W['CD_024']['capes']={'PartsA':{0:(.72,1.25,.18,.9)}}   # just over the saddle: shorter it looked squashed
for m_ in('004','x04'):W['CD_'+m_]['capes']={'Dress':{0:(.81,1.20,.12,.85)}};W['CD_'+m_]['drop']=.0
W['CD_101']['sash']={'Dress':{(20,):(.70,1.0),(25,):(.70,1.0)}}
# After the fourth round. The front panels that end at the arch of the slit, with everything above it as it is, look best: 090y 037 024y
W['CD_309b']['sash']={k_:{p_:(.74,1.03,.012,.03) for p_ in x_} for k_,x_ in W['CD_309b']['sash'].items()}
W['CD_042y']['sash']={k_:{p_:(.74,1.06,.012,.03) for p_ in x_} for k_,x_ in W['CD_042y']['sash'].items()}   # the end goes in behind the belt
W['CD_101']['sash']={'Dress':{(20,):(.70,.93,.016,.012),(25,):(.70,.93,.016,.012)}}   # below the buckle
W['CD_020']['sash']={'Base':{(0,):(.78,1.0,.008),(1,):(.0,1.0),(2,3):(.0,1.0)}}   # the tongue and the tabs stay as they are, only the long panel under them moves
W['CD_030']['slit']['h']=[(.82,0),(.79,.05),(.76,.065),(.2,.10)]   # it begins under the front panel
ARCH=[(.745,0),(.738,.03),(.725,.048),(.69,.06),(.2,.10)]
d=W['CD_090y'];d.pop('panel');d.pop('room');d['gone']={};d['slit']=dict(h=ARCH,but={},beads=False)
d=W['CD_037'];[d.pop(k_,0) for k_ in('slide','cut','push','sash')];d['slit'].update(but={},beads=False)
d=W['CD_024y'];d.pop('cut');d.pop('front');d['leave']={};d['noapron']={};d['slit'].update(but={'Dress':[1,2]},h=[(.745,0),(.738,.05),(.725,.10),(.69,.16),(.2,.18)])
W['CD_145']['slit']['close']=(.05,.16,.72)
for m_ in('004','x04'):W['CD_'+m_]['drop']=.01   # it stays inside the hanging sleeves
W['CD_024']['capes']={'PartsA':{0:(.70,1.36,.22,1.0)}}
W['CD_007'].update(side=0.,most=0.);W['CD_007']['slit']['h']=[(.73,0),(.715,.03),(.69,.045),(.2,.07)]   # the flowers at the hip keep their shape
for m_ in('041','048y','051y'):W['CD_'+m_].pop('narrow')
W['CD_048y']['side']=0.   # white bits of the leg came out at the ankle
W['CD_051y']['slit']['but']={'Dress':[0]}   # the robe under the long flap covers the inner leg
# After the fifth round: a front panel is cut level over the horn, wider than the slit in the skirt under it; nothing is squeezed, and where the hip was drawn in it broke trims, straps and flowers
WIDE=[(.75,0),(.744,.08),(.735,.15),(.2,.20)]
for m_ in('007','309b','030','037'):W['CD_'+m_].pop('narrow')
W['CD_007']['slit']['cut']=[1,93,106,117]
d=W['CD_309b'];d.pop('sash');d.update(most=0.,side=0.);d['slit'].update(but={'Dress':[0]},h=ARCH,more=dict(h=WIDE,only={'Dress':[0]}))
d=W['CD_101'];d.pop('sash');d['slit']=dict(but={'Dress':[2,3,4]},beads=False,h=[(.745,0),(.738,.06),(.725,.12),(.2,.16)])
d=W['CD_030'];d.pop('sash');d['slit'].update(but={'Dress':[19]},h=ARCH,more=dict(h=WIDE,only={'Dress':[19]}));d.setdefault('gone',{}).setdefault('Dress',[]).extend(range(83,101))   # with the fringe of its old end
d=W['CD_020'];d.pop('sash');d['slit'].update(but={'Base':[1,2,3]},h=ARCH)
W['CD_037']['gone']={'Dress':[5,23,35,47]}   # the long part of the pendant
W['CD_145']['slit']['h']=[(.735,0),(.7345,.135),(.2,.14)]
for m_ in('004','x04'):W['CD_'+m_]['capes']={'Dress':{0:(.87,1.25,.12,.85)}}
W['CD_024']['capes']={'PartsA':{0:(.76,1.36,.30,1.0,.8)}}
# After the sixth round
W['CD_007']['slit']['cut']+=[108,114,115]
for k_ in('front','ontop'):W['CD_037'].pop(k_,0)   # the panel stays where it is, so the jewel lies on it
W['CD_037']['gone']={'Dress':[5,23,35]}
W['CD_101']['slit']=dict(but={'Dress':[4,20,25]},beads=False,h=[(.70,0),(.69,.02),(.66,.035),(.2,.06)],more=dict(h=WIDE,only={'Dress':[20,25]}))
W['CD_030'].pop('deep')   # it bent the strap round the sheath
# The front panels keep their hem, fringe and emblem after all: the end slides up along the line of the panel itself and moves with its weights ('own'), so it does not crumple
P_=(5,22,23,25,26,30,33,35,37,40,47,51,53,56,57,58,131,132,133,134,135,165,168,188,191,192,195,198,199,201,202)
d=W['CD_309b'];d['slit'].pop('more');d['sash']={'Dress':{(0,):(.74,1.03,'own')}}
P_30=(19,*range(83,101));d=W['CD_030'];d['slit'].pop('more');d['slit']['but']={'Dress':[*P_30]};d['gone']={};d['sash']={'Dress':{P_30:(.74,1.0,'own')}}
d=W['CD_101'];d['slit']=dict(but={'Dress':[20,25]},beads=False,h=[(.80,0),(.78,.05),(.74,.075),(.2,.11)]);d['sash']={'Dress':{(20,):(.72,.93,'own'),(25,):(.72,.93,'own')}}
d=W['CD_037'];d['slit']['but']={'Dress':[4,*P_]};d['gone']={};d['sash']={'Dress':{(4,):(.74,1.02,'own')}}
d=W['CD_145'];d['slit']=dict(but={'Dress':[99]},beads=False,h=ARCH);d['sash']={'Dress':{(99,):(.74,.93,'own')}}
# Shorter capes: the depth of the folds goes down with the length
for m_ in('004','x04'):W['CD_'+m_]['capes']={'Dress':{0:(.84,1.30,.12,.85)}};W['CD_'+m_]['flat']=.0
d=W['CD_024'];d['capes']={'PartsA':{0:(.74,1.45,.30,.85,.3)}};d['flat']=.6;d['drop']=.0
# After the seventh round
for m_ in('004','x04'):W['CD_'+m_]['flat']=.15
W['CD_x04'].pop('push',0)   # one of the belt's straps stood out over the pommel
W['CD_309b']['sash']={'Dress':{(0,):(.76,1.0,'press')}}   # one cloth with the sides: slid up, it cut the trim over the hips
W['CD_030']['slit']=dict(h=ARCH,part=(.16,{'Dress':[i for i in range(300) if i not in P_30]}))   # its front is open anyway: border and emblem stay whole
d=W['CD_037'];d['slit']['cut']=[2,*B_];d['noapron']={'Dress':[4,*P_]};d['sash']={'Dress':{(4,):(.70,1.02,'own'),(5,23,35):(.71,.93,'own')}}   # the pendant whole, the ruffle ends with the skirt
W['CD_145']['sash']={'Dress':{(99,):(.72,.87,'own')}}   # below the belt
# After the eighth round
W['CD_024'].update(flat=1.,capes={'PartsA':{0:(.82,1.45,.30,1.0,.0)}})   # the pleats stay whole and end above the saddle's rim
W['CD_030']['slit']=dict(h=[(.745,0),(.738,.02),(.6,.03),(.2,.04)],part=(.10,{'Dress':[1]}))   # the skirt only, not the boots
W['CD_024']['slit']=dict(h=[(.66,0),(.65,.03),(.61,.05),(.2,.05)],but={},beads=False)   # opens inside the saddle, so the front panel shows no notch
d=W['CD_145'];d['sash']={'Dress':{(99,):(.72,.90,'own')}};d['slit']['h']=[(.80,0),(.785,.06),(.76,.10),(.72,.125),(.2,.13)]
NEAR['CD_x07']={'still': {'Dress': [*range(2,23),*range(26,33),*range(36,147)]}, 'shut': (40, 40), 'bend': (96, 132), 'knee': 0.32, 'hem': 0.2, 'lose': {'Dress': [(0, 105, 270, 0, 0.36), (0, -90, -20, 0, 0.36)]}}   # its petals round each leg
if os.environ.get('RIDER')=='near':W.update(NEAR)
def closed(d):
    """the same outfit without the riding slit and what makes way for it: for the wyvern (rider_outfits.py THIRD), over whose low neck a whole skirt drapes"""
    return {k:v for k,v in d.items() if k not in('narrow','leave','slit','front','ontop','gone','sash','panel','slide','lose','one')}
if os.environ.get('RIDER')=='whole':
    W.update({k:closed(d) for k,d in W.items() if 'slit' in d})
    for k_,v_ in {1:'035 050 030 043 042y 090y',2:'050y 041 024y 031y 028',3:'091 049 010 091y'}.items():   # settle.under: the raised back of the wyvern's saddle
        for m_ in v_.split():W['CD_'+m_]['under']=k_
