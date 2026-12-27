"""CD_142: leather breeches like her bodice, seamed and riveted, with the red border and white triangles of her skirt over the knee between steel rings, above her own laced sandals; the skirt ends over the thighs with its border"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5,under=['Keep']);D=g.shape;K=g.e.named('Keep')[0];a.ready({D:[4],K:[0]});a.drop([4]);a.coat(0,.72,slim=.5,sh=K)
    lea=g.fabric(430,1530,540,1670,size=100);red=g.fabric(1660,230,1880,310,size=100);st=g.fabric(740,800,900,890,size=60);tri=a.turn(g.cut(1516,78,1545,304));ink=(40,24,14)
    side=lambda c:[c.groove(c.line([(x,1.05),(x,.70),(90,.665)],1.4),.8,ink) for x in(66,114)]
    p=a.pants('tight',lea,hem=.36,decos=[side,a.studs([(x,y) for x in(73,107) for y in(.98,.92,.86,.80,.74)],4,st),a.field([(-125,.645),(305,.645),(305,.565),(-125,.565)],red),a.frieze(tri,.590,.568,n=2,r=.074),a.ring(.647,4,st),a.ring(.563,4,st),a.zig(6,.505,.475,1.6,lea.dyed(k=.55)),a.ring(.415,6,lea.dyed(k=.7)),a.seam(270,ink=ink)],most=.012,under=[2,3])
