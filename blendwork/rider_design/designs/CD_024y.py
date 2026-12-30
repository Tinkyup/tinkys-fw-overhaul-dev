"""CD_024y: under her own feathered peplum a short white skirt made anew, with the sage flames and the row of feathers of her train along the hem and the narrow panel with its silver drop before; white riding shorts with a gold edge over her own white and gold leg armour"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc();K=g.e.named('Keep')[0];k=(pc==0)&(P[:,1]<.93)&(g.e.on(D,'Sk|Apron|Cloth')>.3);wh=g.fabric(1700,520,1780,690,size=50).dyed((236,236,240));gold=g.fabric(1220,1780,1370,1980,size=60);sage=wh.dyed((128,122,92));gr=wh.dyed((186,184,190));ln=(140,138,152)
    a.shorts(wh,hem=.79,least=.008,most=.016,decos=[a.ring(.80,5,gold),a.seam(90),a.seam(270)])
    v=np.flatnonzero(k);q['drop'][v]=9;q['done'][v]=True;a.drop([1,2,10,11]);a.drop([0],K)
    H,f_,b_,w_=a.short(.68,.09,.13,.06);lo=H
    def draw(c):
        x=np.linspace(0,1,15);r=np.sqrt(np.clip(1-(2*x-1)**2,0,1));u=7.5
        for i in range(-1,26):   # the feathers
            b=u*i;c.groove(c.line([(b,lo+.060),(b,lo+.014)],1.4),.8,ln);c.groove(c.line(np.c_[b+u*x,lo+.014-.011*r],1.5),.9,ln)
        for i in range(-1,7):   # the flames over them
            t=30*i+15;W=15;e=[(t-W,lo+.092),(t-W*.55,lo+.066),(t-W*.30,lo+.050),(t,lo+.030),(t+W*.30,lo+.050),(t+W*.55,lo+.066),(t+W,lo+.092),(t+W*.62,lo+.094),(t+W*.30,lo+.078),(t+W*.22,lo+.100),(t,lo+.066),(t-W*.22,lo+.100),(t-W*.30,lo+.078),(t-W*.62,lo+.094)]
            m=c.poly(e);c.put(m,sage,up=.9,ao=.4,aomm=3);c.ink(m,1.1,dark(sage))
            p=[(t-3.4*np.sin(np.pi*k_)**.9,lo+.076+.105*k_) for k_ in x]+[(t+3.4*np.sin(np.pi*k_)**.9,lo+.076+.105*k_) for k_ in x[::-1]];m=c.poly(p);c.put(m,gr,up=.3);c.ink(m,.9,ln)
        o=[(-9,1.12),(13,1.12),(12,lo+.045),(8,lo+.030),(5,lo+.036),(0,lo+.018),(-9,lo+.03)];m=c.poly(o);c.put(m,wh,up=2.,ao=.6,aomm=5);c.ink(m,1.3,ln);c.groove(c.line([(10,1.1),(9.4,lo+.050)],1.3),.6,ln)
        p=[(4.6*np.sin(np.pi*k_**.7)*s,lo+.075+.085*(1-k_)) for s in (1,) for k_ in x]+[(-4.6*np.sin(np.pi*k_**.7),lo+.075+.085*(1-k_)) for k_ in x[::-1]];m=c.poly(p);c.put(m,gr,up=1.6,ao=.5,aomm=4);c.ink(m,1.2,dark(gr));l=c.line([(0,lo+.165),(0,lo+.24)],5);c.put(l,gold,up=1.4);c.ink(l,1.,dark(gold));m=c.dots([(0,lo+.166),(0,lo+.070)],7);c.put(m,gold,up=1.8);c.ink(m,1.,dark(gold))
    a.skirt(wh,H,f_,b_,on=[],top=1.075,flare=w_,lift=.004,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.asis([0],out=.004,y=.93)]
