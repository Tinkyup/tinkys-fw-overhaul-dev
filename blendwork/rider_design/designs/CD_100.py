"""CD_100: her own navy gown with its magenta chain and the magenta drape over it, only shorter, under the draped sashes as on foot; navy riding shorts with a magenta edge, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;navy=g.fabric(1260,1560,1600,1900,size=60);mag=g.fabric(130,1330,600,1700,size=60).dyed((186,74,180))
    a.drop([53,55,44,45,60,61,74,75]);a.shorts(navy,decos=[a.ring(.786,4,mag),a.seam(90),a.seam(270)])
    P=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==1)&(P[:,1]<.985)));a.drop([0,20]);H,f_,b_,w_=a.short(.66,.06,.13,.12);lo=H   # gown and drape cut short curled up at the hem (critics, 2026-12-30): made new, navy with the magenta drape gathered round the hips
    mg=mag.dyed((150,56,146))
    def draw(c):
        x=np.linspace(0,1,15);ed=[(56-10*np.sin(np.pi*t*.5)+22*t*t,1.10-(1.10-lo+.03)*t) for t in x]
        m=c.poly([*ed,(196,lo-.03),(196,1.10)]);c.put(m,mg,up=1.,ao=.6,aomm=6)
        k=c.line([(-9,lo+.012),(75,lo+.012)],5);c.put(k,mag,up=.6);c.ink(k,.9,dark(mag,.6))
        k=c.line([(66,lo+.030),(196,lo+.030)],7);c.put(k,navy,up=.3)
        for a_,b_2,d in((62,150,.075),(56,166,.125),(54,180,.175)):   # the gathered folds of the drape
            c.groove(c.line([(a_+(b_2-a_)*t,1.055-d*np.sin(np.pi*(.12+.76*t))**.9+.02*t) for t in x],2.2),1.3,dark(mag,.55))
        q=c.poly([(-16,1.10),(16,1.10),(13,.825),(-13,.825)]);c.put(q,mg,up=1.2,ao=.6,aomm=5)
        for t in(4,10):c.groove(c.line([(t,1.09),(t*.9,.85)],1.8),1.,dark(mag,.55))
        for t in(28,42):c.groove(c.line([(t,1.04),(t+1.5,lo+.02)],1.6),.6,dark(navy,.55))
        for t in(96,118,140,160):c.groove(c.line([(t,.93),(t+2,lo+.035)],1.8),.8,dark(mag,.6))
    a.skirt(navy,H,f_,b_,on=[],top=1.03,flare=w_,lift=.004,ppm=560,decos=[draw]);g.untangle=True
