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
w('100',close={'Dress':{1:.80}},level={'Dress':{0:.46}},nolining={'Dress':[0]},over={'Dress':{0:.012}})   # the overskirt level, with its trim; the navy skirt all round
