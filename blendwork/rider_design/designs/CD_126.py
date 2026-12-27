"""CD_126: trousers of his paint-spattered lilac cloth with the dark red flames of his tabard at the side and a red bound hem, over his own dark boots; robe, tabard and leather skirt end over the thighs"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5);D=g.shape;a.ready({D:[0,3,4]});a.coat(3,.80,slim=.45,cut=False,top=1.04);a.coat(0,.80,slim=.5,top=1.05,cut=False,even=True);P=g.e.sh[D]['P'];v=(a.pc()==0)&(P[:,1]<1.02);P[v,2]*=1.05
    li=g.fabric(200,560,1100,700,size=240);red=g.fabric(1010,1290,1130,1330,size=40);fl=g.cut(1008,980,1122,1262,only=((66,36,48),70));bk=g.fabric(150,150,700,330,size=200);sil=g.fabric(760,1830,820,1880,size=30)
    p=a.pants('regular',li,hem=.64,decos=[a.emblem(fl,60,.735,.115,r=.095),a.emblem(fl,180,.735,.115,r=.095),a.field([(-125,.60),(305,.60),(305,.50),(-125,.50)],bk),a.teeth(9,.615,.585,.55,bk),a.zig(9,.605,.575,3,sil),a.ring(.500,9,red),a.ring(.528,3,red),a.seam(270,ink=(60,52,84))],under=[5,6])
    a.strap(.677,.052,red,[a.ring(.690,3,sil)],gap=.020)
