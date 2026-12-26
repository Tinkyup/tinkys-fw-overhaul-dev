"""What single outfits need when their own skirt is laid round the legs (wrap.py); all others go without an entry. {outfit: options of peplum.wrapped / wrap.wrap}"""
W={}
def w(m,**k):W.setdefault('CD_'+m,{}).update(k)
w('038y',leave={'Dress':[0]})   # armour and trousers in one piece, no cape
w('048y',gone={'PartsB':[*range(40)]});w('090y',gone={'PartsB':[*range(40)]})   # the crossbows at the hips: half of one had stayed
w('034',hem=.62)   # a narrow front point down to the shin
w('052',hem=.12);w('102',hem=.12)   # no legs under them: down to the shoes
w('113',crop={'Keep':[(.185,[0]),(.55,[1])]},hem=.40);w('113w',crop={'Dress':[(.185,[0]),(.55,[1])]},hem=.40)   # the red underskirt came through, and the folded ruffle at the hem was torn to strips round a leg
w('102',gone={'Dress':[7]})   # the long apron; its place holds the shoes
w('006',capes={'Dress':{6:1.0}})   # the purple panel on the cloak ends with it
w('100',close={'Dress':{1:.80}},level={'Dress':{0:.46}},nolining={'Dress':[0]},over={'Dress':{0:.012}},line={'Dress':{0:.006}})   # the overskirt level, with its trim; the navy skirt all round
# found at the second look, all from three sides
w('020',over={'Dress':{4:.022}});w('020y',over={'Dress':{2:.012}})   # the underskirt came through the upper one at the knee
w('086',lose={'Dress':[(2,155,195,.72,.81),(11,155,195,.70,.81)]});w('018',lose={'Dress':[(0,100,270,.5,.72)]});w('026y',lose={'Dress':[(17,170,270,.45,.80)]})   # tips of the hem that hung under the thigh
w('034',lose={'Dress':[(9,120,270,.5,.74)]});w('101',lose={'Dress':[(3,150,270,.3,.52),(4,150,270,.3,.52)]});w('049y',lose={'Dress':[(0,100,270,.3,.88)]});w('047y',lose={'Dress':[(1,150,270,.3,.52)]})
w('031',lose={'Dress':[(2,170,270,.3,.52)]});w('x06',lose={'Keep':[(0,150,270,.3,.52)]});w('108',gone={'Far':[0]})
w('007',gone={'Keep':[2,4]});w('041',crop={'Dress':[(.80,[5])]})   # the vine and the ends of the bow, longer than the skirt
w('038y',gone={'Dress':[17,25,34,32]});w('033',gone={'Dress':[66]});w('048y',gone={'PartsB':[*range(40)],'Dress':[59]});w('050',gone={'Dress':[19]})   # a sword that went through the knee, a ribbon on edge, holders of what is gone
w('119',gone={'PartsA':[*range(60)],'Dress':[18]});w('030',leave={'Dress':[7,9]})
w('054',leave={'Dress':[0,1,8,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,41,42,47,58]})   # short frills that end above the saddle: whole
w('054y',lose={'Dress':[(1,120,270,.6,.80),(5,-90,270,0,.60)]});w('034y',lose={'Dress':[(6,-90,270,.70,.80)]});w('090y',lose={'Dress':[(12,-90,270,.4,.6),(1,-90,-40,.4,.60),(1,215,270,.4,.60)]})
w('002x',lose={'':[(1,-90,-20,.3,.52),(1,200,270,.3,.52)]});
w("012",crop={"Dress":[(.195,[0])]})   # its train lies flat on the ground: torn round the leg
w('006',onto={'Dress':([6,87,91],'Mant',.045)},gone={'Dress':[38,69]})   # the cloak came through the purple strip
w('003',front2={'PartsA':{2:(.93,1.12)}})   # the red panel with the gold leaves, from the chest to under the belt
w('136',but={'Dress':[103,125,126,127,128]},ride={'Dress':[([125,126,127,128],3,None),([103],3,.86)]},leave={'Dress':[13,41]},front={'Dress':{13:(.82,0),41:(.90,0)}})   # the leather strips lie on the blue apron and go with it
