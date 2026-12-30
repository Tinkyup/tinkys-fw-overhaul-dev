"""CD_093: her own sage skirt with its zigzag border and over it the pale sash, only shorter, cut slanting and open over her left thigh as on foot; belt, tabs and shorts as they were"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();q=g.e.sh[D];X=q['P'];v=np.flatnonzero(pc==2);k=1-.13*np.clip((X[v,1]-.84)/.10,0,1);X[v,0]*=k;X[v,2]*=k;q['done'][v]=True   # her shorts came through the skirt under the belt
    sg=g.fabric(180,600,330,860,size=70).dyed((122,148,110))
    s=a.bycolour([0],lambda c,p:p[:,1].min()<.27,top=1.05);w=a.bycolour([0],lambda c,p:.40<p[:,1].min()<.60 and len(p)>60,top=1.2)
    a.mine(sg,([0],dict(where=s,y0=1.06,low=.24,relief=.4)),([0],dict(where=w,y0=1.06,low=.47,relief=.3,out=.022,lining=False)),H=.63,front=.06,back=.20,flare=.20)
    a.rigid([8,25,48,49,62])   # the dagger stays stiff
    a.drop([40])   # the red tab under the sash behind came through it
    a.forward(y0=1.0,k=.34)   # the front whole over the lap
    g.last=[*getattr(g,'last',[]),lambda:a.lap([38,59,60],y0=1.0,k=.80,tilt=.36,out=.052,narrow=0)]   # the coral tabs before it
    g.last=[*getattr(g,'last',[]),lambda:a.lap([9],y0=.99,out=.008,narrow=.1,back=True,k=.62)]   # the end of the sash behind stops above the saddle
    g.last.append(lambda:a.asis([10],out=.004))   # the belt lies over the skirt all round
