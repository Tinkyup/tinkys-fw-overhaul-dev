M='._CD1__Mt_'
CAPES={'CD_'+k:[dict(chains=c,**o) for c,o in v] for k,v in {
 '004':[('._CD1__(Mt|Rl|Rr)_',dict(T=1.25,H=.88,whole=[('Dress',0)]))],'x04':[('._CD1__(Mt|Rl|Rr)_',dict(T=1.25,H=.88,whole=[('Dress',0)]))],
 '003':[(M,dict(T=1.05))],'042':[('L_CD1__Mt_',{})],'042y':[('L_CD1__Mt_',{})],'020y':[(M,dict(H=0.9))],'025y':[(M,{})],'024':[('C_CD1__Mt_',dict(whole=[('PartsA',0)],T=1.2))],'002':[('._CD1__M[lr]_',dict(T=.95))],'002x':[(M,{})],
 '145':[('C_CD1__Ma_',dict(H=0.84))],'095':[(M,dict(H=0.9))],'006':[('C_CD1__M[ct]_',dict(H=0.92))],'047y':[('C_CD1__Ma_',{})],'052y':[('C_CD1__M[lr]_',{})],'x07':[('._CD1__T[lr]_',dict(T=.95))],'019y':[(M,dict(H=0.84))],'033y':[('C_CD1__Ma_',dict(H=0.84))],
 '023y':[('L_CD1__St_',{})],'053y':[(M,dict(H=0.92))],'028':[('C_CD1__Bk_',{})],'028y':[(M,{})],'037':[('C_CD1__Ma_',{})],'034':[('._CD1__S[lr]_',{})],'034y':[('C_CD1__Ma_',dict(H=0.84))],'038':[('._CD1__M[af]_',{})],'038y':[(M,{})],
 '041':[('C_CD1__B[lr]_',{})],'089':[('C_CD1__Mn_',{})],'018y':[(M,dict(H=0.92,T=1.05))],'043':[('L_CD1__Mt_',{})],'012':[(M,dict(H=0.90,cone=.3))],'050y':[('[LR]_CD__M[lr]_',dict(H=1.0,T=1.30))],'108':[('C_CD1__Ta_',{})],'109':[(M,dict(H=0.9,T=1.08))],'120':[(M,dict(H=0.92))],'126':[(M,{})],'133':[(M,dict(H=0.9))],
 '022x':[('._CD0__Mt_',{})],'115':[(M,dict(H=0.9))],'143':[('._CD__Mt_',dict(H=0.9))],
}.items()}
# skirts at riding length: {outfit: what is added to or left out of the pieces found by themselves (ridingcape.skirtpieces), other heights}
SK=dict(skirt=True,cone=.5,H=.70,T=.94,spread=.25,keep=(.14,.8),front=.07);d=lambda *i,s='Dress':[(s,k) for k in i]
SKIRTS={'031':dict(add=d(1)),'031y':dict(add=d(1),front=.14,open=(.9,1.7)),'100':dict(add=d(1)),'107':{},'113':{},'025':{},'025y':{},'002':dict(add=d(0)),'002x':dict(add=[('Dress',0),('Dress',6)]),'024':dict(front=.14,open=(.7,1.4)),'024y':{},'145':dict(add=d(0)),'010':{},'010x':{},'091':{},'091y':{},
 '049':dict(add=d(0)),'050':{},'050y':dict(H=.74,front=.12,open=(.9,1.7),cone=.62),'052':dict(add=d(2)),'052y':{},'007':dict(add=d(0,s='Keep'),H=.80,front=.11,open=(.9,1.7)),'x07':{},'033':{},'033y':{},'023y':dict(add=d(0,s='Keep')),'048y':{},'090y':{},'037':dict(add=d(0)),'093':{},'044':{},'044y':{},'097y':{},'102':dict(H=.78,front=.10),
 '012':dict(add=d(0),H=.80,front=.08,open=(.9,1.7)),'103':dict(add=d(0,2,5,6)),'104':{},'113w':{},'142':{},'309b':{}}
for k,v in SKIRTS.items():CAPES.setdefault('CD_'+k,[]).append({**SK,**v})
# men: their hip is 9 cm higher; robes and coat tails end at the middle of the thigh, over the trousers the designs give them
SM={**SK,'H':.79,'T':1.03,'front':.08}
MEN={'005x':dict(add=d(9,10,13)), '005':dict(add=d(3)), '006':dict(add=d(0)), '020y':dict(), '020':dict(add=d(11)),
 '032':dict(add=d(0,2,3)), '030':dict(add=d(19,23)), '042':dict(add=d(4)), '047':dict(add=d(2,3,9)), '047y':dict(add=d(1)), '051y':dict(add=d(0,1)),
 '053y':dict(add=d(0,27)), '086':dict(add=d(2)), '087':dict(add=d(0,1)), '095':dict(add=d(0,16,17)), '101':dict(add=d(2,3,20,25,30)), '106x':dict(add=d(0,1,2)),
 '109':dict(add=d(3,4)), '108':dict(add=d(0)), '115':dict(add=d(0,3)), '119':dict(add=d(0)), '120':dict(add=d(1)), '129':dict(add=d(0,12)),
 '126':dict(add=d(0,3)), '131':dict(add=d(0,1)), '135':dict(add=d(0)), '141':dict(add=d(0)), 'x06':dict(add=d(1)+d(0,s='Keep')), 'x04':dict(skip=d(0),add=d(2),H=.86,cone=.3)}
for k,v in MEN.items():CAPES.setdefault('CD_'+k,[]).append({**SM,**v})
