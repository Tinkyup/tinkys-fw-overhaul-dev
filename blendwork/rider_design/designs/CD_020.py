"""CD_020: full breeches of his red cloth with the rose hem and its yellow scrolls, gathered over his dark leggings; the leather apron with the gold drops close to the body, his crimson sash cut short with its gold fringe"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;B=g.e.named('Base')[0];a.ready({D:[4,15,1,11]});a.drop([4,15,1]);a.drop([4,6,7,14,16],B);g.crop(D,[29,30],.45,below=False)
    red=g.fabric(700,900,900,1100,size=130);rose=g.fabric(1180,1700,1300,1830,size=90);yel=g.fabric(150,1780,320,1840,size=50);hide=g.fabric(1660,560,1880,640,size=60);scr=g.cut(884,1656,1072,1798,only=((186,168,84),70),soft=22)
    p=a.pants('baggy',red,top=1.16,hem=.42,decos=[a.field([(-120,.60),(300,.60),(300,.40),(-120,.40)],rose),a.frieze(scr,.588,.478,n=4,r=.095,mirror=True),a.seam(92,ink=(110,14,16)),a.ring(.60,3,yel)],under=[29,30])
    a.tube('cuff',hide,.455,.415,[a.ring(.449,3,yel),a.ring(.421,3,yel)],out=.012)
    a.coat(11,.80,slim=.8);a.over([],D)
    v=[i for i in range(a.pc(B).max()+1) if g.e.sh[B]['P'][a.pc(B)==i,1].min()<.99];a.sash(v,None,True,sh=B)
