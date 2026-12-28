"""CD_102: dark trousers and boots with the gold cords and rings of the robe; the robe and its teal panels end over the thighs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.drop([7])   # the ornament of the front hem folded up into a bag on the lap
    dk=g.fabric(560,1300,760,1700,size=130);teal=g.fabric(700,800,760,860,size=60);gold=g.fabric(480,400,760,460,size=60);lea=g.fabric(150,1050,300,1200,size=80)
    def cord(c):
        for s in(1,-1):
            t=np.linspace(0,1,30);l=np.c_[90+s*(22-16*t**2),1.04-.36*t];m=c.line(l,4.5);c.put(m,gold,up=1.2,ao=.4,aomm=3);c.ink(m,1.,dark(gold));t=np.linspace(0,2*np.pi,24);r=c.line(np.c_[90+s*6+5.5*np.cos(t),.668+.008*np.sin(t)],3.6,True);c.put(r,gold,up=1.3);c.ink(r,1.,dark(gold))
    p=a.pants('regular',dk,hem=.42,decos=[a.field([(66,1.05),(114,1.05),(102,.74),(90,.70),(78,.74)],teal),cord,a.field([(-125,.565),(305,.565),(305,.51),(-125,.51)],teal,edge=(3.6,gold)),a.seam(270)])
    a.boots(lea,.45,[a.band(.016,.010,.41,.16,teal,(3.,gold))],foot='low' if not a.F else 'Flow',cuff=(teal,.036,[a.ring(.446,3.4,gold),a.ring(.419,3.4,gold)]))
    q=g.e.sh[D];f=g.e.faces(D,0);pc=a.pc();b=np.unique(f[pc[f[:,0]]==0]);v=np.flatnonzero((pc==7)&(q['P'][:,2]<-.02)&(q['P'][:,1]<1.02));pol=lambda p:np.c_[np.arctan2(p[:,0],-p[:,2])*.18,p[:,1]*.7];d,i=cKDTree(pol(q['P'][b])).query(pol(q['P'][v]),k=20);n=i[:,0]
    q['W'][v]=q['W'][b[n]];q['I'][v]=q['I'][b[n]];R=np.hypot(*q['P'][b][:,[0,2]].T)[i].max(1)+.010;r=np.hypot(*q['P'][v][:,[0,2]].T);q['P'][v[:,None],[0,2]]*=np.maximum(R/r,1)[:,None];q['done'][v]=True   # the gold panels lie on the robe and move with it
    a.charm([14,16,17,19,21,22,54,55],group=True,bone={'Jnt_C_Hip':.5,'Jnt_C_Spine1':.5})   # the golden pendant is one stiff thing
