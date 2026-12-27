"""CD_007: white breeches with the dark vines of her gown wound round them and her heart blossoms down the side, her leaf skirt over the hips, boots of dark leaf leather under the gold greaves and rings"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=e_keep(g,a);g.crop(K,[0],1.0)
    white=g.fabric(1380,1560,1460,1660,size=60).dyed((222,226,224));vine=g.fabric(20,960,170,1020,size=40).dyed((50,98,96));leaf=g.fabric(1100,220,1180,260,size=30).dyed((30,72,76));pale=g.fabric(1250,560,1330,620,size=40);gold=g.fabric(520,1395,740,1420,size=20)
    heart=a.pick(1050,15,1245,200)
    def vines(c):
        for a0,k in((0,1),(120,1),(240,1),(60,1),(180,1),(300,1)):
            y=np.linspace(1.08,.38,60);x=a0-90+(1.08-y)*300
            for o in(-360,0,360):m=c.line(np.c_[x+o,y],3.4);c.put(m,vine,up=1.4,ao=.5,aomm=3);c.ink(m,.8,dark(vine))
    p=a.pants('tight',white,top=1.0,hem=.415,decos=[vines]+[a.emblem(heart,a0,y,.075,r=.075) for a0,y in((98,.74),(82,.665),(98,.59))],most=.013,least=.007)
    b=a.boots(leaf,.45,[a.zig(6,.44,.40,4,pale),a.seam(180,y0=.44,y1=.2,ink=(16,40,44))],foot='Flow',strap=False,cuff=(pale,.030,[a.ring(.447,2.5,vine),a.ring(.427,2.5,vine)]))
    for q in b[:2]:g.inside(q,D,[6,7,9,10],gap=.003,wide=3,deep=.05)
def e_keep(g,a):
    K=g.e.named('Keep')[0];D=g.shape;low=a.find(-1,.72);low=[i for i in low if i not in(6,7,9,10)];a.ready({D:[6,7,9,10],K:[0]});a.drop(low);a.drop([i for i in range(1,a.pc(K).max()+1)],K);return K
