"""CD_030: maroon trousers with the flames of his robe's hem, gathered into wrapped boots; at the hips maroon panels with the same flames, his orange apron and black back panel shorter with their hems"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;w=[i for i in range(a.pc().max()+1) if i in(13,14) or i in a.find(.10,.34)];a.ready({D:[1,3,19,23]+w});a.drop([1,3,37,44]+w);[a.coat(i,.80,slim=.5) for i in(19,23)]
    red=g.fabric(100,850,650,1150,size=120);cream=g.fabric(720,1560,820,1900,size=50);black=g.fabric(1720,320,1980,560,size=80)
    fl=a.lines(80,1180,662,1366,tol=34)
    p=a.pants('baggy',red,hem=.42,decos=[a.frieze(fl,.60,.47,n=2,r=.092),a.seam(92),a.seam(270)])
    a.boots(red,.445,[a.wraps((34,14,16),11,.42,.14)],foot='low',cuff=(red,.045,[a.ring(.435,3,cream),a.ring(.411,3,cream)]))
    a.hip('panel','square',90,red,.070,1.05,.79,w1=.088,lines=[(0,2.2,cream)],more=lambda c:c.stamp(fl,[(-.086,.850),(.086,.850),(.088,.791),(-.088,.791)]))
