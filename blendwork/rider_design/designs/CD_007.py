"""CD_007: the petal skirt ends on the thigh, her own vines and gold greaves below, with boots of dark leaf leather; white riding shorts with the vine lines of the skirt"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    white=g.fabric(1380,1560,1460,1660,size=60).dyed((222,226,224));vine=g.fabric(20,960,170,1020,size=40).dyed((50,98,96));leaf=g.fabric(1100,220,1180,260,size=30).dyed((30,72,76));pale=g.fabric(1250,560,1330,620,size=40);gold=g.fabric(520,1395,740,1420,size=20)
    a.drop(range(1,8),g.e.named('Keep')[0]);a.drop([i for i in a.find(-1,.70) if a.e.sh[D]['uv'][a.pc()==i].min(0)[0]*2048>1060 and (a.pc()==i).sum()<260]);a.drop([i for i in a.find(.05,.20) if abs(a.e.sh[D]["P0"][a.pc()==i][:,0].mean())>.18]);
    def vines(c):   # the green lines that run slanting down the white skirt
        for x in range(-150,330,60):
            s=np.linspace(0,1,24);l=np.c_[x+34*s+5*np.sin(s*5),1.02-.245*s];m=c.line(l,4.5);c.put(m,vine,up=.8,ao=.3,aomm=3);c.ink(m,.8,(28,60,60))
    a.shorts(white,least=.007,most=.013,decos=[vines,a.ring(.786,5,vine)])
    b=a.boots(leaf,.45,[a.zig(6,.44,.40,4,pale),a.seam(180,y0=.44,y1=.2,ink=(16,40,44))],foot='Flow',strap=False,cuff=(pale,.030,[a.ring(.447,2.5,vine),a.ring(.427,2.5,vine)]))
