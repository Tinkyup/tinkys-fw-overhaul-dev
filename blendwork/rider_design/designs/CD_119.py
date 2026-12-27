"""CD_119: slate trousers with a riveted leather strip and his belt's iron rosettes down the side, a band of the engraved iron over the knee between straps, in his own armoured boots; the kilt ends over the thighs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,2]});a.drop([2]);a.coat(0,.80,slim=.5,top=1.02)
    sl=g.fabric(1100,1600,1660,1880,size=120);lea=g.fabric(1850,1190,1930,1370,size=70);iron=g.fabric(860,650,900,720,size=40);ro=a.pick(140,4,280,147);bd=g.cut(520,742,690,792)
    g.crop(D,[18,19],.497,below=False)
    p=a.pants('regular',sl,hem=.482,decos=[a.stripe(92,30,lea,y0=1.05,y1=.70,edge=(3.4,iron)),*[a.emblem(ro,92,y,.036,r=.095,up=1.6) for y in(.99,.92,.85,.78,.72)],a.ring(.625,9,lea),a.ring(.640,3,iron),a.ring(.610,3,iron),a.lozenges(8,.578,.040,2.4,iron,rows=2),a.ring(.540,9,lea),a.ring(.553,3,iron),a.ring(.527,3,iron),a.seam(270)]);g.outside(p,D,[18,19],.482,.50)
