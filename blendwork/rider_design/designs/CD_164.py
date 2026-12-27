"""CD_164: his red riding trousers, full above and gathered at the shin, with the dark hem and its row of spades and staples, over his green leather leggings, with shoes of the same leather"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[9,10,5]});a.drop([9,10]);g.crop(D,[5],.405,below=False)
    red=g.fabric(200,1720,420,1880,size=110).dyed(k=1.12);green=g.fabric(1320,280,1500,430,size=90);black=g.fabric(80,1190,900,1370,size=100).dyed((38,46,44));mint=g.fabric(1350,900,1480,960,size=40)
    band=a.lines(12,1420,496,1612,tol=45)
    p=a.pants('baggy',red,hem=.41,decos=[a.frieze(band,.56,.43,n=2,r=.092),a.stripe(90,24,black,y0=1.05,y1=.62,edge=(3,mint)),a.ring(.43,12,black)])
    b=a.shoes('soft',green,k=1.1,top=.125);g.inside(b,D,[5],gap=.004,wide=2);g.bare(-.2,.40)
    a.tube('garter',black,.435,.400,[a.ring(.429,2.6,red),a.ring(.406,2.6,red)],out=.013)
    a.knee('spade',green.dyed(k=1.15),w=.040,y0=.640,y1=.490,lines=[(0,3.4,green.dyed(k=.6)),(6,1.6,mint)],gem=(red.dyed((210,16,44),mu=(60,60,255,255)),.566,.018))
