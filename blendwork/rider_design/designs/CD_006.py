"""CD_006: his white coat ends at the hip with its gold hem, plum breeches with the pointed bands of his stole, ram's-horn guards on the knees and white boots with gold under the anklets"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,1]});g.crop(D,[1],1.0);a.coat(0,.92,top=1.12,cone=.25,cut=False)
    plum=g.fabric(560,1700,680,1900,size=70);white=g.fabric(1180,1300,1290,1410,size=90);gold=g.fabric(980,1960,1060,2030,size=50);cream=g.fabric(1790,1880,1830,1990,size=30)
    medal=g.cut(936,280,1200,548)
    p=a.pants('regular',plum,hem=.40,decos=[a.zig(4,.760,.680,17,cream),a.zig(4,.715,.635,7,cream),a.stripe(90,16,gold,y1=.74,edge=(2.5,cream)),a.seam(270)])
    b,t,c,*_=a.boots(white,.44,[a.band(.016,.010,.40,.15,plum,(3.,gold)),a.zig(4,.36,.31,6,gold)],cuff=(gold,.045,[a.ring(.437,3,cream),a.ring(.402,3,cream)]));a.drop(a.find(.05,.35))
    a.knee('disc',cream,w=.050,y0=.598,lines=[(0,4,gold)],stamps=[(medal,.548,.088)])
    a.over([10,38,41,86,90,3]);a.front(plum,.060,1.02,.85,lines=[],more=lambda c:[a.vee(c,.955,-.045,20,cream,w=.06),a.vee(c,.905,-.045,8,cream,w=.06)])
