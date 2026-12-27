"""CD_025y: the first tier of her blue gown stays as a short skirt, the tabard ends in its gold scrolls before the saddle; cream breeches with the gold loops of her cape down to a gold cuff"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,1,4,74,75]});a.drop([4,74,75]);a.coat(0,.80,slim=.42);a.trim([1],.97,True)
    cream=g.fabric(200,1330,420,1420,size=70);gold=g.fabric(1330,1100,1380,1220,size=40);loops=g.cut(100,1545,650,1975,key=(226,214,208),tol=30,soft=24);scr=g.cut(1056,1640,1230,1810,key=(228,216,208),tol=30,soft=24);cor=g.fabric(1500,1120,1560,1400,size=40)
    p=a.pants('tight',cream,hem=.44,decos=[a.frieze(loops,.76,.54,n=1,r=.075),a.seam(270,ink=(150,130,120)),a.ring(.515,3,cor)],most=.012,under=[7,8])
    a.tube('cuff',gold,.475,.435,[a.ring(.468,2.4,cor),a.ring(.442,2.4,cor)],out=.012)
    a.front(cream,.050,.99,.79,kind='square',lines=[(0,4.5,gold)],stamps=[(scr,.875,.085,gold.mu)])
