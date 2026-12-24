import sys,re;sys.path.insert(0,'/home/user/tinkys-fw-overhaul-dev/blendwork/rider_outfits')
from tview import *
src=open('/home/user/tinkys-fw-overhaul-dev/blendwork/rider_outfits/CD_005.py').read()
T=re.search(r"    e\.trousers\(.*\n",src).group(0);SL=re.search(r"slit=\(.*\)\)",T).group(0)[:-1]
sash="(.62,.42,.62),38)"
V={'A':("A: wide trousers, longer sash",T.replace("[.25,.97]","[.20,.97]").replace("[.25,.33,.50,.70,.86],[.090,.106,.118,.110,.114]","[.20,.30,.50,.70,.86],[.125,.140,.142,.125,.118]"),"(.75,.55,.7),38)",.25),
 'B':("B: split skirt to the knee, bare shins","    e.trousers(n,np.flatnonzero(pc==2),([.06,.97],[.44,.97]),([.44,.60,.80,.90],[.135,.130,.122,.114]),span=(20,300),shin=False,hang=.22,out=.03,split=.93,"+SL+")\n",sash,.62),
 'C':("C: split skirt past the knee, longer sash","    e.trousers(n,np.flatnonzero(pc==2),([.06,.97],[.33,.97]),([.33,.50,.70,.90],[.135,.132,.124,.114]),span=(20,300),shin=False,hang=.26,out=.03,split=.93,"+SL+")\n","(.75,.55,.7),38)",.62)}
def one(k):
    t,tr,sa,cut=V[k];s=src.replace(T,tr).replace(sash,sa).replace(">.32)",">%s)"%(.32 if k=='A' else cut));assert s!=src
    g={'__name__':'x'};exec(s,g);o='/tmp/w/cand/%s/CD_005.bfres.zst'%k;g['build'](o)
    b=rider('CD_005',o);P=plan();m=mounted(b,'CD_005',P,'CD_290','IdleLoop',[.4])[0]
    return label(np.concatenate([picture(m[0],b,m[1],m[2]-np.array([0,.2,0]),y,q,Wd=520,H=560,sc=340) for y,q in((35,15),(75,5),(-60,8),(150,15))],1),t,26)
if __name__=='__main__':
    with Pool(3) as p:R=p.map(one,'ABC')
    Image.fromarray(np.concatenate(R)).save(sys.argv[1],quality=88)
