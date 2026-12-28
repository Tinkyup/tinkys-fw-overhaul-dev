"""CD_020y: full breeches of his orange cloth with the yellow stars and arches of its hem, gathered into black cuffs with gold rings over his boots; the dark apron with its gold drops lies close to the body"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=g.e.named('Keep')[0];a.ready({D:[2,8,11],K:[1]});a.drop([2,8,11]);a.drop([1,13,16,18],K)
    org=g.fabric(1180,960,1330,1120,size=110);yel=g.fabric(360,1000,500,1150,size=90).dyed((206,176,92));sand=g.fabric(1080,1298,1180,1312,size=14).dyed((176,132,104));black=g.fabric(640,1500,740,1700,size=80)
    hem=g.cut(1118,1160,1362,1325)
    p=a.pants('baggy',org,hem=.42,decos=[a.frieze(g.cut(1167,1158,1315,1300),.70,.555,n=4,r=.10),a.field([(-120,.545),(300,.545),(300,.40),(-120,.40)],black),a.ring(.553,3,black),a.seam(92,ink=(120,52,30))],under=[5,6])
    a.tube('cuff',black,.485,.405,[a.ring(.478,3.4,yel),a.ring(.412,3.4,yel)]+[a.studs([(x,.445) for x in range(-90,270,60)],13,yel),a.studs([(x,.445) for x in range(-90,270,60)],9,black),a.studs([(x,.445) for x in range(-90,270,60)],5,yel)],out=.013)
    a.drop([i for i in range(4,66) if i not in(5,7,13,14,17,18)],K);a.above([5,7],K,gap=.007,low=.60)   # the golden fringe hung free between the thighs; the red flaps lie on them
