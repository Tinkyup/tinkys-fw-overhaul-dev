"""CD_091y: the gown as a short riding skirt, whole: the green panels with their woven border, ringed emblem and tassels over the pale pleated skirt with its row of rings, the teal strip with its chain before; olive riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([i for i in a.find(.10,.32,-1) if a.e.sh[D]['P0'][a.pc()==i][:,2].max()<-.15])
    ol=g.fabric(630,500,800,740,size=100);cr=g.fabric(560,1035,800,1075,size=40);br=g.cut(137,90,222,1010);rg=a.lines(285,1738,705,1936,tol=40)
    a.shorts(ol,decos=[a.ring(.786,4,cr),a.seam(90),a.seam(270)])
    q=g.e.sh[D];P=q['P0'];pc=a.pc();uv=q['uv']%1;g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.075)&(uv[:,0]>.25)));a.drop([13]);a.drop([i for i in range(20,pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<.30 and P[pc==i,1].min()>.15 and np.hypot(P[pc==i,0],P[pc==i,2]).mean()>.18])
    disc=[i for i in range(14,pc.max()+1) if (pc==i).any() and P[pc==i,1].min()>1.0 and P[pc==i,1].max()<1.12 and np.hypot(P[pc==i,0],P[pc==i,2]).mean()<.24]
    pale=g.fabric(1110,1200,1500,1300,size=90).dyed((226,222,206));ring=g.cut(1058,776,1186,1010,key=(146,152,104),tol=30,soft=16);ch=g.cut(600,106,1160,170);te=g.fabric(450,120,470,420,size=20).dyed((58,124,98));tab=g.cut(440,540,520,900,key=(58,124,98),tol=34,soft=16)
    g.hard=[(D,i) for i in disc];a.robe(ol,pale,cr,ring,ch,.735,over=disc,top=1.13,ink=(96,84,56))
    a.tab(te,tab,0,.825,w=8.5,top=1.13,point=.030,lift=.018,r=.17,flare=.17,decos=[lambda c:[c.put(c.line([(x,1.2),(x,.86),(0,.826)],3.),cr,up=.6) for x in(-7.6,7.6)]])
