"""CD_044: navy breeches with the peach ribbons of her bodice crossing the thighs and the white zigzag of her skirt, under her own red straps and leg armour; the skirt with its flames ends higher"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[2,28,29]});a.coat(2,.80,slim=.5)
    nv=g.fabric(880,1080,1060,1220,size=90);pe=g.fabric(1300,130,1880,160,size=20);zz=g.cut(50,1808,1080,1905,key=(208,138,86),tol=60,soft=24)
    z=[i for i in a.find(.40,.80)]
    p=a.pants('tight',nv,hem=.43,decos=[a.quilt(3,.80,.60,(30,26,40)),a.zig(3,.80,.66,7,pe),a.zig(3,.80,.66,7,pe,phase=60),a.seam(270)],most=.010,least=.002,under=z);g.inside(p,D,[15,18],gap=.008,wide=4);red=g.fabric(980,300,1040,420,size=40);a.tube("band",red,.775,.722,[a.ring(.770,2,red.dyed(k=.7)),a.ring(.727,2,red.dyed(k=.7))],out=.0135)
