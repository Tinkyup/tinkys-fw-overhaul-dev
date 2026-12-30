import numpy as np
M='._CD1__Mt_'
CAPES={'CD_'+k:[dict(chains=c,**o) for c,o in v] for k,v in {
 '004':[('._CD1__(Mt|Rl|Rr)_',dict(T=1.25,H=.88,whole=[('Dress',0)]))],'x04':[('._CD1__(Mt|Rl|Rr)_',dict(T=1.25,H=.88,whole=[('Dress',0)]))],
 '003':[(M,dict(H=0.82,T=1.30,plain=.85))],'042':[('L_CD1__Mt_',{})],'042y':[('L_CD1__Mt_',{})],'020y':[(M,dict(H=0.84,T=1.30,plain=.85))],'025y':[(M,{})],'024':[('C_CD1__Mt_',dict(whole=[('PartsA',0)],T=1.2))],'002':[('._CD1__M[lr]_',dict(T=.95))],'002x':[(M,{})],
 '145':[('C_CD1__Ma_',dict(H=.82,T=1.25,plain=.6))],'095':[(M,dict(H=0.84,T=1.30,plain=.85))],'006':[('C_CD1__M[ct]_',dict(H=0.86,T=1.25,cone=.3,whole=[('Mant',0),('Dress',6)],cut=[('Mant',0,.50),('Dress',6,.50)]))],'047y':[('C_CD1__Ma_',{})],'052y':[('C_CD1__M[lr]_',{})],'x07':[('._CD1__T[lr]_',dict(T=.95))],'019y':[(M,dict(H=0.84))],'033y':[('C_CD1__Ma_',dict(H=0.84))],
 '023y':[('L_CD1__St_',{})],'053y':[('L_CD1__Mt_',dict(H=.80,T=1.42,plain=.95)),('R_CD1__Mt_',dict(H=0.90,T=1.30,plain=.9))],'028':[('C_CD1__Bk_',dict(back=.12,vent=(.45,1.05)))],'028y':[(M,dict(H=0.84,T=1.30,plain=.85))],'037':[('C_CD1__Ma_',{})],'034':[('._CD1__S[lr]_',{})],'034y':[('C_CD1__Ma_',dict(H=0.84))],'038':[('._CD1__M[af]_',{})],'038y':[(M,{})],
 '041':[('C_CD1__B[lr]_',{})],'089':[('C_CD1__Mn_',{})],'018y':[(M,dict(H=0.72,T=1.42,plain=.75,cut=[('PartsA',0,.60)]))],'043':[('L_CD1__Mt_',{})],'012':[(M,dict(H=.83,T=1.25,low=.80,plain=.85,cut=[('Dress',2,lambda P:np.interp(abs(P[:,0]),[.05,.11,.19,.30],[1.0,.82,.76,.84]))]))],'050y':[('[LR]_CD__M[lr]_',dict(H=1.0,T=1.30))],'108':[('C_CD1__Ta_',{})],'109':[(M,dict(H=0.84,T=1.30,plain=.85))],'120':[(M,dict(H=0.86,T=1.30,plain=.85))],'126':[(M,{})],'133':[(M,dict(H=1.0,plain=.7)),('R_CD1__Mr_',dict(H=1.0,T=1.40,spread=1.,keep=(.10,.9)))],
 '022x':[('._CD0__Mt_',{})],'115':[(M,dict(H=0.84,T=1.30,plain=.85))],'143':[('._CD__Mt_',dict(H=0.84,T=1.30,plain=.85))],
 # the units this mod adds, and the other capes that reached the mount
 '144':[('._CD1__Mt_',dict(H=.80,T=1.35,plain=.75))],'348a':[('._CD__M_',dict(H=.82,T=1.30,plain=.85))],'138':[('._CD__M_',dict(H=.82,T=1.30,plain=.85))],'124':[('._CD__Mt_',dict(H=.82,T=1.30,plain=.8))],'112':[('C_CD1__Mt_',dict(H=.82,T=1.30,plain=.9))],
 '163':[('C_CD1__Mt_',dict(H=.80,T=1.30,plain=.9))],'017y':[('C_CD1__Mt_',dict(H=.82,T=1.30,plain=.85))],'027y':[('C_CD1__Mt_',dict(H=.87,T=1.20,plain=.85))],'029y':[('C_CD1__Mt_',dict(H=.84,T=1.35,plain=.85))],'040':[('C_CD1__Mt_',dict(H=.82,T=1.30,plain=.85))],'114':[('C_CD1__Mt_',dict(H=.76,T=1.20,plain=.85))],
 '036y':[('C_CD__Mt_',dict(H=.78,T=1.20,plain=.85))],'088y':[('L_CD1__Mt_',dict(H=.88,plain=.8))],'022y':[('L_CD1__Mt_',dict(H=.82,plain=.8))],
}.items()}
# skirts at riding length: {outfit: what is added to or left out of the pieces found by themselves (ridingcape.skirtpieces), other heights}
SK=dict(skirt=True,slide=.05,lap=.9,cone=.5,H=.70,T=.94,spread=.25,keep=(.14,.8),front=.07,back=.09);d=lambda *i,s='Dress':[(s,k) for k in i]
SKIRTS={'031':dict(add=d(1)),'031y':dict(add=d(1),front=.14,open=(.9,1.7)),'100':dict(add=d(1)),'107':{},'113':dict(back=.18),'025':{},'025y':{},'002':dict(add=d(0)),'002x':dict(add=[('Dress',0),('Dress',6)]),'024':dict(front=.14,open=(.7,1.4)),'024y':dict(back=.17),'145':dict(add=d(0)),'010':dict(back=.12),'010x':{},'091':{},'091y':{},
 '049':dict(add=d(0)),'050':{},'050y':dict(H=.74,front=.12,open=(.9,1.7),cone=.40,slim=.85),'052':dict(add=d(2)),'052y':{},'007':dict(add=d(0,s='Keep'),cut=[('Keep',0,.42)],H=.80,front=.11,open=(.9,1.7)),'x07':{},'033':{},'033y':{},'023y':dict(add=d(0,s='Keep')),'048y':dict(slim=.72,cone=.35),'090y':dict(cone=.35),'037':dict(add=d(0),back=.05),'093':{},'044':{},'044y':{},'097y':{},'102':dict(add=d(0),H=.72,T=1.25,cone=.25,slide=0,front=.05,back=.16,open=(.6,1.3),cut=[('Dress',3,.80)]),
 '012':dict(add=d(0),H=.80,front=.08,open=(.9,1.7)),'103':dict(add=d(0,2,5,6),back=.12),'104':{},'113w':dict(back=.18),'142':{},'309b':{},'125':dict(add=d(0)),'022y':dict(add=d(0)),'008':dict(add=d(1,2,3,4,20,9,10,11,12,13,14,15,16,17,32,33,34,35,36,37,38,39,40),fan=((0,1.0,-.10),(.62,.62,.62)))}
for k,v in SKIRTS.items():CAPES.setdefault('CD_'+k,[]).append({**SK,**v})
# men: their hip is 9 cm higher; robes and coat tails end at the middle of the thigh, over the trousers the designs give them
SM={**SK,'H':.79,'T':1.03,'front':.08,'cone':.32}
MEN={'019y':dict(add=d(1),H=.70),'144':dict(add=d(0),H=.72),'005x':dict(add=d(9,10,13)), '005':dict(add=d(3),back=.14), '006':dict(add=d(0),keep=(.22,.38),H=.82), '020y':dict(), '020':dict(add=d(11)),
 '032':dict(add=d(0,2,3)), '030':dict(add=d(19,23)), '042':dict(add=d(2,4)), '047':dict(add=d(2,3,9)), '047y':dict(add=d(1)), '051y':dict(add=d(0,1,s='Keep'),H=.80,cone=.3),
 '053y':dict(add=d(0,27)), '086':dict(add=d(2)), '087':dict(add=d(0,1),cut=[('Dress',1,.57)],front=.14,open=(.7,1.3)), '095':dict(add=d(0,16,17)), '101':dict(add=d(2,3,20,25,30)), '106x':dict(add=d(0,1,2),back=.13),
 '109':dict(skip=d(3,4,16,17,18,20,22),keep=(.10,.8)), '042y':dict(add=d(2,23)), '018y':dict(add=d(1,2)), '108':dict(add=d(0)), '115':dict(add=d(0,3)), '119':dict(add=d(0)), '120':dict(add=d(1)), '129':dict(add=d(0,12)),
 '126':dict(add=d(0),skip=d(3,7,*range(16,23),*range(31,38))), '131':dict(add=d(0,1)), '135':dict(add=d(0)), '141':dict(add=d(0)), 'x06':dict(add=d(1)+d(0,s='Keep'),cut=[('Keep',0,.44)]), 'x04':dict(skip=d(0),add=d(2),H=.90,cone=.15)}
for k,v in MEN.items():CAPES.setdefault('CD_'+k,[]).append({**SM,**v})
# every point keeps its place across the back (see mapper: plain): hangs smoother than the other cut, compared side by side in the saddle
PLAIN={k:1.18 for k in '025y 002x 052y 019y 033y 034y 041 012 022x'.split()}|{k:1.28 for k in '042 042y 047y 038 038y 089 108 126 004 x04'.split()}
for k,v in PLAIN.items():CAPES['CD_'+k][0].update(plain=.85,T=v)
# over the raised back of a saddle the middle of a cape's hem is higher: there the game pushed the lowest joints up and folded the cape (CD_018y, CD_112)
ARCH={k:.12 for k in '112 020y 003 095 109 115 120 028y 143 138 348a 124 017y 029y 040 114 163 144 133 022x 034y 038y 002x 025y 052y 004 x04 126'.split()}|{'018y':.05,'003':.17}
for k,v in ARCH.items():CAPES['CD_'+k][0].update(back=v,vent=(.35,.85))
# compared side by side in the saddle: on these the surplus cloth of the skirt stays gathered below the belt; cut off there, layers and borders of theirs came apart
for k in '005x 006 020 023y 037 042y 047 048y 050 051y 052 052y 101 103 109 113 113w 115 131 145 309b x04'.split():CAPES['CD_'+k][-1].update(gather=True)
# and here the raised back of the saddle stood through the skirt
for k,v in {'042':.13,'049':.27,'090y':.17,'309b':.16,'129':.13,'091':.115,'086':.15,'108':.17,'031y':.14,'131':.14,'135':.19}.items():CAPES['CD_'+k][-1].update(back=v)
# coats, kilts and tabs that keep their length, only behind they end above the raised back of the saddle
RE=dict(skirt=True,lap=0,plain=1.,spread=.25,keep=(.10,.9),vent=(.45,1.1),T=1.03)
REAR={'088y':dict(add=d(4,21),H=.80,back=.13),'163':dict(add=d(0),hide=1,H=.68,back=.19),'348a':dict(add=d(0,11),H=.76,back=.15),'138':dict(add=d(0,8),H=.76,back=.15),'089':dict(add=d(0,7,134,137,150),H=.71,back=.16,T=.98),
 '143':dict(only=1,add=d(10),H=.80,T=1.02,back=.10),'022x':dict(add=d(8,58,60,62),only=1,cut=[('Dress',8,.72)],H=.84,T=.99),'026y':dict(only=1,add=d(17,22),cut=[('Dress',17,.72)],H=.82,back=.10),'018':dict(only=1,add=d(18,36,41,43),H=.80,back=.10),
 '017y':dict(add=d(2,23),H=.72,back=.19,T=1.05)}
for k,v in REAR.items():CAPES.setdefault('CD_'+k,[]).append({**RE,**v})
# the outfit's own shorts or thigh pieces end where the skirt covers them (build.hidden)
for k,v in {'093':d(2),'144':d(14,15)}.items():CAPES['CD_'+k][-1].update(own=v)
# chosen side by side: the pleated hem before the lap; the cream robe ends above its slits in a clean line
CAPES['CD_024'][-1].update(front=.05,open=(.5,1.1),gather=True);CAPES['CD_052'][-1].update(cut=[('Dress',2,.70)],cone=.3)
CAPES['CD_006'][-1].update(cone=None,plain=.9,poke=.08);CAPES['CD_042'][-1].update(add=d(2,4),back=.07,gather=True)
CAPES['CD_024y'][-1].update(cut=[('Dress',0,lambda P:np.where(P[:,2]<.03,.70,.60)),('Dress',11,.6),('Keep',0,.6)],gather=True,back=.10,plain=.9,cone=.35)
CAPES['CD_107'][-1].update(skip=[('PartsA',i) for i in range(9,53)])
CAPES['CD_115'][-1].update(H=.76,cone=None,plain=.95,back=.14);CAPES['CD_002'][0].update(cut=[('Dress',2,.64),('Dress',3,.64)]);CAPES['CD_107'][-1].update(own=d(2))
CAPES['CD_032'][-1].update(cone=None,plain=.95,gather=True)
CAPES['CD_031y'][-1].update(gap=.022,snug=.5,cut=[('Dress',1,.12)])   # its torn hem went in and out of the thigh
# long skirts and robes are taken up in the middle, their own hem is sewn on at riding length (ridingcape.splice)
_D=lambda i:('Dress',i)
for cone,v in ((.5,{
 '031y':dict(splice=.60),'031':{},'025':{},'024':dict(arms=True),'145':{},'010':{},'052':dict(splice=('band',.10,.9),cut=(),poke=.10),'052y':{},'033':{},'025y':dict(parts={_D(4):.79,_D(1):.68}),'002':dict(splice=.60,poke=.08),'002x':dict(splice=(.84,.46,.75)),'010x':dict(splice=(.90,.62,.40),back=.05),'049':dict(splice=(.80,.66,.42),back=.13),
 '050':dict(splice=(.84,.52,.62)),'050y':dict(splice=.56,skip=[_D(5),_D(6)]),'090y':dict(splice=(.88,.74,.8)),'044y':dict(splice=('band',.24,.6),back=.05),'102':dict(splice=.60,cut=(),back=.06),
 '104':dict(splice=(.80,.53,.5)),'142':dict(splice=.68,H=.70),'309b':dict(splice=.72,H=.70),'125':dict(splice=.62),'022y':dict(splice=.60),'023y':dict(splice=(.80,.50,.35)),'100':dict(splice=.56,poke=.08),
 '113':dict(splice=.56,back=.12),'113w':dict(splice=.56,back=.12),'048y':dict(splice=(.79,.36,.8)),'091y':dict(splice=(.79,.17,.8)),'037':dict(splice=(.88,.40,.55)),'093':dict(splice=(.80,.42,.7),poke=.06),
 '091':dict(splice=(.80,.33,.55)),'x07':dict(splice=('band',.45,.6),H=.66,back=.12),'163':dict(H=.70,back=.06,poke=.12,gap=.014,snug=.5,thin=(.04,.006,.13),own=[_D(i) for i in (8,9,51,52)]),'033y':dict(splice=(.90,.55,.55))}),
 (.32,{'042':{},'115':dict(splice=('band',.13,.8)),'019y':{},'005':dict(splice=.70,H=.76),'005x':dict(splice=.68,H=.76),'006':dict(splice=(.92,.72,.6),cut=(),H=.76),'020y':dict(splice=(.93,.60,.5),H=.74),'020':dict(splice=(.90,.64,.5),H=.74),'032':dict(splice=.67,H=.74),
 '030':dict(splice=(.88,.70,.5),H=.74),'047':dict(splice=(.92,.80,.6),H=.76),'047y':dict(splice=('band',.24,.6),H=.76,own=[_D(5)],poke=.08),'051y':dict(H=.80,poke=.08),'053y':dict(splice=('band',.12,.9),H=.76,back=.17),
 '086':dict(H=.76),'087':dict(splice=.62,H=.74,cut=(),poke=.08),'095':dict(splice=(.90,.66,.85),H=.76),'101':dict(splice=.62,H=.76,back=.12,parts={_D(20):None,_D(25):None}),'106x':dict(splice=.70,H=.76,parts={_D(0):.84}),
 '109':dict(splice=.66,H=.74),'042y':dict(splice=.66,H=.74),'018y':dict(splice=(.92,.74,.55),H=.74),'120':dict(splice=(.90,.50,.5),H=.76),'129':dict(splice=.72,H=.78,parts={_D(12):(.92,.62,.7)}),
 '126':dict(splice=(.90,.68,.5),H=.72,back=.17),'131':dict(splice=.68,H=.76,back=.18),'135':dict(splice=.70,H=.80),'144':dict(splice=(.82,.60,1.),H=.70),'x06':dict(splice=(.84,.50,.5),cut=(),H=.78,back=.12),
 'x04':dict(splice=('band',.10,.9),H=.80),'119':dict(splice=.66,H=.79),'141':dict(splice=.62,H=.74),'108':dict(splice=.70,H=.80,back=.10),'143':dict(add=[_D(7),_D(10)],splice=(.90,.72,.55),H=.76,front=.04)})):
    for k,o in v.items():CAPES['CD_'+k][-1].update(dict(gather=True,trim=True,keep=(.05,1.),slide=0,cone=cone,**o))
# the raised back of the saddle (CD_288 is the highest) still stood through these: their hem ends higher behind
for k,v in {.13:'025y 024 002 033y 033 023y 037 144 163 022y 010 050 104 031 052y 145 049 048y 091y 100',.15:'010x 042 042y 006 047 051y 086 087 141 005x 032 019y 020 020y 030 047y 095 119 120 126 129',.165:'018y 002x 090y'}.items():
    for i in k and v.split():CAPES['CD_'+i][-1].update(back=k)
for k,v in {.17:'037 033 010 050 115 047 144',.19:'018y 052y 010x 051y 086 002x 023y 309b',.12:'050y'}.items():
    for i in v.split():CAPES['CD_'+i][-1].update(back=k)
CAPES['CD_050y'][-1].update(splice=('band',.10,.9));CAPES['CD_052'][-1].update(splice=.66);CAPES['CD_120'][-1].update(splice=.62);CAPES['CD_309b'][-1].pop('splice')
CAPES['CD_042'][-1].update(skip=[('Dress',2)],back=.12)   # the green wrap keeps its point and its emblem, the black kilt under it is cut
CAPES['CD_090y'][-1].update(skip=[('Dress_PartsB',i) for i in range(28)])
for k in '309b','145':CAPES['CD_'+k][-1].update(thin=(.016,.035,.2))
CAPES['CD_052'][-1].update(own=[('Dress',4)])
CAPES['CD_025y'][-1].update(parts={('Dress',4):.79,('Dress',1):.80});CAPES['CD_090y'][-1].update(back=.20)
for k,b in {'089':.17,'012':None,'348a':.20,'138':.20,'017y':.20,'107':.13}.items():CAPES['CD_'+k][-1].update(dict(trim=True) if b is None else dict(trim=True,back=b))
for k,o in {'348a':dict(back=.27),'138':dict(back=.27),'107':dict(back=.18,thin=(.035,.01,.13),poke=.10),'007':dict(trim=True),'044':dict(trim=True,back=.15),'097y':dict(trim=True,back=.15),'103':dict(trim=True,back=.15),'017y':dict(back=.24)}.items():CAPES['CD_'+k][-1].update(o)
CAPES['CD_088y'][-1].update(trim=True,splice=('band',.08,.9))
# without a splice the hem is still pushed up behind: only as much as the raised back of the saddle needs
for k,v in {.0:'012',.045:'031 024 145 010 033 309b 052y 025 007 103 097y 044',.08:'042 107',.10:'086 051y 348a 138 017y'}.items():
    for i in v.split():CAPES['CD_'+i][-1].update(back=k)
for k,v in {.065:'031 010 103 097y',.075:'052y',.055:'044 024',.105:'107'}.items():
    for i in v.split():CAPES['CD_'+i][-1].update(back=k)
for k in '037 010x 050 023y'.split():CAPES['CD_'+k][-1].update(T=1.01)
for k in '018y 144'.split():CAPES['CD_'+k][-1].update(T=1.10)
for k,v in {'018y':.16,'010x':.15,'023y':.13}.items():CAPES['CD_'+k][-1].update(back=v)
for k,v in {'018y':.19,'010x':.10,'107':.14,'086':.13}.items():CAPES['CD_'+k][-1].update(back=v)
CAPES['CD_010x'][-1].update(back=.125)
CAPES.pop('CD_003')   # its cape is cut and hemmed anew (atelier.py, recut())
del CAPES['CD_142']
def newskirt(*ids):
    """these have a new short skirt of their own (atelier.py, skirt()): only the cape rows stay"""
    for i in ids:
        CAPES['CD_'+i]=[s for s in CAPES.get('CD_'+i,[]) if not s.get('skirt')]
        if not CAPES['CD_'+i]:del CAPES['CD_'+i]
newskirt('107','052','103')
newskirt('163','100','348a')
newskirt('010','031','125');CAPES.pop('CD_094',None)
newskirt('093','113w','119','047y')
newskirt('012','002','143','044y')
for _i,_n in(('012',5),('002',4)):
    for _s in CAPES.get('CD_'+_i,[]):_s['soft']=_n
newskirt('101','024y','088y','097y')
newskirt('141','086','090y','007','023y','025y')
CAPES['CD_028']=[]
newskirt('052y','106','144')
for _s in CAPES.get('CD_144',[]):_s['soft']=6
RECUT={}   # {outfit: how its cape is cut and hemmed anew (atelier.py, recape())}
def recape(i,H,**k):
    i='CD_'+i;c=[s for s in CAPES.get(i,()) if not s.get('skirt')];CAPES[i]=[s for s in CAPES.get(i,()) if s.get('skirt')]
    if not CAPES[i]:del CAPES[i]
    RECUT[i]=dict(dict(pat='|'.join('(?:%s)'%s['chains'] for s in c)),H=H,**k)
for _i in '040 029y 028y 020y 112 114 124 126 138 143 163 017y 038y 109 115 120 095 034y 036y 144 025y 053y 004 x04'.split():recape(_i,.93)
for _i,_k in {'040':dict(b=.34),'114':dict(b=.37,mid=.19,zoom=.8),'028y':dict(b=.10,move=(0,-340,.75,(667,1810),0,1,(590,1700,745,1925)),shape=[(667,1713),(703,1804),(724,1836),(733,1862),(724,1888),(703,1904),(667,1913),(631,1904),(610,1888),(601,1862),(610,1836),(631,1804)]),'143':dict(b=.125),'029y':dict(b=.06),'020y':dict(b=.06),'112':dict(b=.06,H=.90),'017y':dict(b=.06),'095':dict(b=.06),'115':dict(move=(0,-205,.86,(1735,890),230))}.items():RECUT['CD_'+_i].update(_k)
for _i in '002x 022x 024 027y 033y 037 038 042 042y 043 047y 052y 088y 089 108 041 145 133 019y 018y 348a 012 006 022y'.split():recape(_i,.90 if _i in '002x 022x 024 033y 037 042 050y 089 145 022y 012 047y 052y 088y 044y'.split() else .93)
RECUT['CD_027y'].update(move=(0,-330,.85,(960,800),60))
newskirt('115','x04','006','x06','018y','031y')
RECUT['CD_006'].update(ppm=800,H=1.19,side=.03,calm=0)
newskirt('020')
RECUT['CD_109'].update(b=.42,zoom=.72,mid=.17)
RECUT['CD_114'].pop('mid');RECUT['CD_114'].pop('b');RECUT['CD_114'].update(move=(0,-428,.60,(478,2011),1130),zoom=1.)
RECUT['CD_120'].update(old=((640,1420),(850,1490),(1096,1510),(1350,1490),(1560,1420)))
RECUT['CD_120'].update(old=((708,1338),(850,1412),(1000,1452),(1075,1456),(1130,1456),(1200,1454),(1350,1412),(1494,1342)))
newskirt('042','095','106x')
recape('002',.86,share=.3)
RECUT['CD_163'].update(edge=((30,500,48,1800),.013))
RECUT['CD_042'].update(edge=((205,780,235,990),.011))
RECUT['CD_043'].update(edge=((8,100,30,600),.012))
RECUT['CD_025y'].update(b=.27,zoom=.66)
RECUT['CD_144'].update(b=.10)

newskirt('024','091')
newskirt('033y','037')
newskirt('050y')
RECUT['CD_017y'].update(b=.48,zoom=.60,mid=.15,H=.92,skip=(('Acc',11),))
RECUT.pop('CD_036y');CAPES['CD_036y']=[dict(chains='[LRC]_CD__Mt_',H=.84,T=1.25,plain=.8,back=.08,vent=(.5,1.1))]   # one cloth with points all round that hangs over the arms too: taken up as a whole, its golden points stay as they are
RECUT['CD_348a'].update(b=.31,zoom=.66,H=.90)
newskirt('145','002x','010x','043','047','135')
newskirt('131','042y','113')
newskirt('309b','049','126')
newskirt('051y','126','108','087','091y','129','104')
RECUT['CD_126'].update(out=.03)
RECUT.pop('CD_133');CAPES['CD_133']=[dict(chains='C_CD1__Mt_',H=.85,T=1.46,plain=.9,depth=0.),dict(chains='R_CD1__Mr_',H=.96,T=1.44,plain=1.,depth=0.)]   # a cape torn to pointed tails, with ties that end in gold points: taken up as a whole, all of them stay
RECUT.pop('CD_109');CAPES['CD_109']=[dict(chains='._CD1__Mt_',H=.84,T=1.50,plain=.9,depth=0.)]+[s for s in CAPES.get('CD_109',[]) if s.get('skirt')]   # taken up as a whole: the crossing gold cords stay whole
RECUT['CD_x04'].update(H=.90,move=(0,-37,.49,(1299,231),130,185,(1233,161,1366,331)))   # the sun stays whole above the hem
RECUT['CD_144'].update(b=.16,H=.90)
newskirt('025')
newskirt('041')
newskirt('022y','033','050','102','088y','109','019y','053y','089','120','005x','032','030','020y','142','x07')   # their own skirts, shortened by atelier.own
RECUT['CD_163'].update(front=lambda P:np.interp(P[:,0],[.04,.12,.30],[1.0,1.06,1.13]))

def meander(c,g,o0,ln):
    """CD_143: his violet meander with its line, straight along the hem between the borders of the sides"""
    t=g.cut(56,430,816,492,only=((98,80,162),58),soft=22);h=.062;w=h*760/62;x0,x1=o0+.075,o0+ln-.075;n=max(1,round((x1-x0)/w*10))/10;u=(x1-x0)/n
    i=0
    while i<n-1e-6:
        f=min(1.,n-i);c.stamp(t if f>.999 else t[:,:int(round(t.shape[1]*f))].view(type(t)) if 0 else t,[(x0+i*u,.030+h),(x0+(i+1)*u,.030+h),(x0+(i+1)*u,.030),(x0+i*u,.030)],up=.2);i+=1
def lozenges(c,g,o0,ln):
    """CD_144: grey edge, a row of grey squares standing on their tips and tan triangles between them"""
    gy=g.fabric(1000,2010,1700,2034,size=20).dyed((98,94,90));ink=(58,50,46);n=int(round(ln/.082));u=ln/n
    m=c.poly([(o0-.02,.016),(o0+ln+.02,.016),(o0+ln+.02,-.03),(o0-.02,-.03)]);c.put(m,gy,up=.3);c.ink(m,1.,ink)
    for i in range(n):
        x=o0+u*(i+.5);m=c.poly([(x,.092),(x+u*.42,.054),(x,.016),(x-u*.42,.054)]);c.put(m,gy,up=.3);c.ink(m,1.,ink)
    for i in range(n+1):
        x=o0+u*i;c.groove(c.line([(x-u*.30,.018),(x,.046),(x+u*.30,.018)],1.3),.6,ink)
def gilded(c,g,o0,ln):
    """CD_348a: the gold border of his cape: two lines, a meander between, a pointed gable over each part and dots beside it"""
    go=g.fabric(560,300,1080,560,size=60).dyed((232,190,138));n=max(1,int(round(ln/.215)));u=ln/n;ink=(120,92,62)
    def put(m,k=.35):c.put(m,go,up=k);c.ink(m,.7,ink)
    for i in range(n):
        x=o0+u*i;L=lambda t,y:(x+u*t,y)
        put(c.poly([L(.07,.030),L(.93,.030),L(.955,.020),L(.045,.020)]))
        b=c.poly([L(.12,.082),L(.88,.082),L(.945,.038),L(.055,.038)]);put(b)
        z=[];k=7;w=.70/k
        for j in range(k):a=.15+w*j;z+=[L(a,.052),L(a,.068),L(a+w/2,.068),L(a+w/2,.052)]
        c.groove(c.line(z,2.2),1.,(74,62,52))
        put(c.poly([L(.29,.090),L(.38,.090),L(.5,.132),L(.62,.090),L(.71,.090),L(.5,.156)]));put(c.poly([L(.43,.090),L(.57,.090),L(.5,.112)]))
        for t in(.17,.83):put(c.dots([L(t,.096)],5.))
    for i in range(n+1):
        x=o0+u*i;put(c.poly([(x-u*.085,.082),(x-u*.045,.082),(x,.050),(x+u*.045,.082),(x+u*.085,.082),(x,.022)]))
RECUT['CD_143'].update(decor=meander,b=.115)
RECUT['CD_144'].pop('mid',0);RECUT['CD_144'].update(decor=lozenges,b=.12,zoom=1.)
RECUT['CD_348a'].update(decor=gilded,b=.18,zoom=1.)
_h=[(828,269),(842,274),(855,286),(866,305),(876,328),(884,348),(903,366),(917,391),(925,418),(940,444),(962,466),(935,467),(888,458),(880,440),(870,431),(860,436),(853,452),(864,470),(849,496),(838,518),(829,540)]
RECUT['CD_138'].update(move=(0,-62,.74,(829,405),0,1,(690,250,976,555)),shape=_h+[(1658-x,y) for x,y in _h[-2:0:-1]])   # the emblem whole, a little smaller, above the hem
RECUT['CD_x04'].update(res=1400)
RECUT['CD_095'].update(H=.95,side=.05,apart=(1,4,5),up=(-.36,.11,.15))   # its long corner went into the back of the flying mounts
def bound(c,g,o0,ln):
    """CD_126: the dark red binding of his cape, whole along the hem"""
    f=g.fabric(1010,1290,1130,1330,size=40);m=c.poly([(o0-.02,-.04),(o0+ln+.02,-.04),(o0+ln+.02,.019),(o0-.02,.019)]);c.put(m,f,up=.8);c.ink(m,1.2,(40,14,18))
RECUT['CD_126'].update(decor=bound)
newskirt('048y')
RECUT['CD_053y'].update(b=.03)
def arches(c,g,o0,ln):
    """CD_145: the border of his cape, whole along the new hem: the arches with their turquoise lines and the row of fans above them"""
    t=g.cut(1268,1934,1332,2040);fan=g.cut(1300,1818,1360,1906,key=(136,124,236),tol=30,soft=20);n=max(1,int(round(ln/.045)));u=ln/n;c.put(c.poly([(o0-.02,.18),(o0+ln*.45,.18),(o0+ln*.45,-.02),(o0-.02,-.02)]),g.fabric(1180,1660,1300,1700,size=60))
    for i in range(n):x=o0+u*i;c.stamp(t,[(x,.072),(x+u,.072),(x+u,-.002),(x,-.002)],up=.2)
    for i in range(1,n,3):x=o0+u*(i+.5);c.stamp(fan,[(x-.030,.150),(x+.030,.150),(x+.030,.086),(x-.030,.086)],up=.2)
RECUT['CD_145'].update(decor=arches,b=.16,side=.03)
def fringed(c,g,o0,ln):
    """CD_037: the fringe of her shawl; the lozenges and cream blossoms go up whole above it"""
    ink=(34,34,96);n=int(ln/.017)
    for i in range(n+1):x=o0+ln*i/n;c.groove(c.line([(x,.052),(x,-.02)],2.),1.,ink)
RECUT['CD_037'].update(decor=fringed,b=.06,move=(0,-150,1.,(280,600),240))

# a cape's own collision values at riding length: {outfit: (joints, radius, rows that are tested as capsules)}. The pack's longer reach (capework/cape_grow_run.sh: 4 cm and a capsule on every joint) was made for the long
# cape beside the horse; on the short one it held the middle of the hem up on the saddle and pushed the side out over the shield arm (owner, 2026-12-28). These are the game's own values
CLOTH={'CD_036y':(r'ClothCD__Mt_\d(\d)$',.02,())}
def chevrons(c,g,o0,ln):
    """CD_040: the border of his cloak, whole along the new hem: cream with olive lozenges and coral ones between, black lozenges in the hollows of the zigzag, and the coral and pale zigzag lines above"""
    ol=g.fabric(420,190,560,260,size=60);cr=ol.dyed((206,194,176));co=ol.dyed((222,106,80));bk=ol.dyed((46,34,40));pa=ol.dyed((178,168,156));ink=(96,88,74);n=max(1,int(round(ln/.088)));u=ln/n
    z=lambda up:[(o0+u*i/2,(.108 if i%2 else .160)+up) for i in range(-1,2*n+2)]
    c.put(c.poly([(o0-.02,.27),(o0+ln+.02,.27),(o0+ln+.02,-.03),(o0-.02,-.03)]),ol)
    c.put(c.poly([(o0+ln+.05,-.03),(o0-.05,-.03),*z(0.)]),cr,up=.1);c.put(c.line(z(.012),5.),co);c.put(c.line(z(.034),5.5),pa)
    d=lambda x,y,w,h:c.poly([(x,y+h),(x+w,y),(x,y-h),(x-w,y)])
    for i in range(-1,n+1):
        x=o0+u*(i+1.);m=d(x,.064,u*.30,.044);c.put(m,ol);c.put(d(x,.064,u*.13,.019),cr);x-=u/2;c.put(d(x,.104,u*.10,.020),bk);c.put(d(x,.050,u*.14,.021),co)
RECUT['CD_040'].update(decor=chevrons,b=.20)
def higher(u):
    """CD_112: where the picture of the shortened cape is taken from: the emblem whole, at 62 of 100, above the hem; the plain cloth round it gives"""
    u=np.asarray(u,float);x=u[:,0]-1032;y=u[:,1];f=lambda t:t*t*(3-2*t);a=f(np.clip((y-170)/130,0,1));e=400+.21*(y-150).clip(0);t=np.abs(x);z=np.where(t<262,t/.62,np.interp(((t-262)/np.maximum(e-262,1)).clip(0,1),[0,1],[0,1])*(np.maximum(e,440)-422)+422);return np.c_[1032+np.sign(x)*(t*(1-a)+z*a),y*(1-a)+(915+(y-650)/.62)*a]
RECUT['CD_112'].update(shift=higher)
def keyband(c,g,o0,ln):
    """CD_028y: the pale border of his cape, whole along the new hem: two stripes and the band with its key pattern"""
    pa=g.fabric(1180,1000,1560,1030,size=20).dyed((205,200,198));ink=(150,34,38);n=max(1,int(round(ln/.030)));u=ln/n
    for a,b in((.010,.020),(.031,.073),(.084,.094)):c.put(c.poly([(o0-.02,b),(o0+ln+.02,b),(o0+ln+.02,a),(o0-.02,a)]),pa,up=.2)
    z=[]
    for i in range(n+1):x=o0+u*i;z+=[(x,.044),(x,.060),(x+u/2,.060),(x+u/2,.044)]
    c.groove(c.line(z,2.),1.,ink)
RECUT['CD_028y'].update(decor=keyband)
# 2026-12-30: with the lance the Great Knight leans far back in the thrust, and the lower end of these capes went into the armour of the horse: shorter still
for _k,_h in {'004':.94,'020y':1.06,'018y':1.03}.items():RECUT['CD_'+_k].update(H=_h,side=.07)
# 2026-12-30: capes that hang like the game's own riding cape (falls.py); {outfit: how}
# not here: scarves, sashes and ties, and the short mantles that lie over the arms (036y, 163), which already hang as the game's do
RECUT['CD_046y']=dict(pat='(?:C_CD1__Mt_)',H=1.0)
FALL={'CD_'+k:{} for k in '003 109 133 036y'.split()}|{k:{} for k in RECUT if k[3:] not in '163 041 012 108 004 x04 006'.split()}
for _k,_v in {'003':dict(pat='_CD1__Mt_'),'040':dict(pat='_CD1__M[ta]_'),'109':{},'133':dict(nar=.36),'120':{},'144':{},'042':dict(nar=.46,same=True),'042y':dict(nar=.46,same=True),'024':dict(),'019y':dict(most=.024,same=True),'034y':dict(),'145':dict(clear=.07),'022x':dict(clear=.07,up=.07,push=((-.085,1.34),.07,.024),rest=None),'027y':dict(rest=None),'095':dict(clear=.03,top=1.22)}.items():FALL['CD_'+_k].update(_v)
RECUT['CD_020y'].update(b=.27,zoom=.60)
RECUT['CD_095'].update(b=.012)
# the shares and joints of the game's own cape, only nearer together: where an arm came through, or tails and ties tore apart (2026-12-30)
for _k in '133 034y 024 046y 145 040'.split():FALL['CD_'+_k]={**FALL.get('CD_'+_k,{}),'game':True}
FALL['CD_053y'].update(nar=.36,calm=[(3,2,.85)])   # its white half is cut to 70 cm beside the middle: the corner stood out as a tongue
FALL['CD_029y'].update(ylow=-20.)   # his belt stands out far at the sides: its studs came through where the cape swung forward past it in the blow
FALL['CD_052y'].update(glue=.06)   # the bow lies over the slit: with the nearest cloth's shares its loops were pulled apart to both halves
for _k in '003 120 124 143 144'.split():FALL['CD_'+_k].update(blur=.04)   # folds and lining over the raised arm on the same shares: they cut through each other in the blow (critics, 2026-12-30)
for _k in '112 126'.split():FALL['CD_'+_k].update(ylow=-15.)   # plates and belt stand out under the hem: it swung into them
FALL['CD_115'].update(blur=.04)
FALL['CD_109'].update(stay=[('109_PartsA__Mat_Dress',{0,1,2}),('109_Dress__Mat_Dress',{0,1,2})])   # the grey flaps under his shoulder plates go with the plates: on the cape's shares they splayed into needles
# compared side by side in the game's idle, run and attack (2026-12-30): these fall smoother with the game's own shares and joints, only shortened: cloaks over the arms, whose folds tore or crumpled when hung anew, and capes that hung awry
for _k in '144 120 126 020y 003 036y 133 022x 024 027y 033y 038 047y 002x 018y 034y 052y 053y'.split():FALL.pop('CD_'+_k,None)
for _k in '095'.split():FALL['CD_'+_k].update(blur=.04)   # a tear down the side where lining and cloth had different shares
