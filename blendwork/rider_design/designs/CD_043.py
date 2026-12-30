"""CD_043: his own blue skirt with the cream teeth, the furs over it, the bone arch and its plates behind and the skull pendants, only shorter, the waist as on foot; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;q=g.e.sh[D];P=q['P0'];X=q['P'];pc=a.pc()
    bl=g.fabric(1580,560,1840,700,size=100)
    a.mine(bl,([6],dict(y0=1.06)),([0],dict(y0=1.05,out=.014,relief=1.,lining=False)),([62,63,64,65,66,67,68,81,82,83],dict(y0=1.02,wide=.20,low=.62,out=.030,lining=False)),H=.66,front=.11,back=.27)
    for k,sg in(([46,73,79],-1),([47,74,80],1)):   # the two skull pendants lie along the thighs, each as one stiff thing
        a.rigid(k,turn=-38,lean=10,move=(0,.004,.012),pivot=(sg*.105,1.02,.12),bone={'Jnt_C_Hip':1.})
    a.rigid([48],move=(0,.006,.016))   # the buckle of bone lies whole on the pelt
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([2],y0=0.99,k=0.80,tilt=0.30,out=0.034,narrow=.1),)]   # front panels whole over the lap
    def off():   # the pelt behind lies on the saddle's back instead of in it
        q=g.e.sh[D];X=q['P'];k=np.isin(a.pc(),[1]);t=np.clip((1.07-X[:,1])/.07,0,1)*k*np.clip(-X[:,2]/.10,0,1);t=t*t*(3-2*t);r=np.hypot(X[:,0],X[:,2])+1e-6;X[:,0]+=X[:,0]/r*.020*t;X[:,2]+=X[:,2]/r*.020*t;u=np.clip(-X[:,2]/.12,0,1)*k;X[:,1]=np.where(X[:,1]<1.12,1.12-(1.12-X[:,1])*(1-.62*u),X[:,1]);q['done'][t>0]=True;print('  pelt off the saddle',int((t>0).sum()))
    g.last.append(off)
    def close():   # behind, the fur of the pelt lies closer to the hips: the high back of the Ornius saddle came through it
        q=g.e.sh[D];X=q['P'];k=np.flatnonzero((a.pc()==1)&(X[:,2]<0)&(X[:,1]>.94)&(X[:,1]<1.14));x,y,z=X[k].T;u=np.clip((.20-np.abs(x))/.06,0,1)*np.clip((y-.94)/.04,0,1)
        in_=np.array([np.percentile(-z[(np.abs(y-t)<.03)&(np.abs(x)<.12)],12) if ((np.abs(y-t)<.03)&(np.abs(x)<.12)).sum()>5 else np.nan for t in np.linspace(.86,1.14,15)]);t_=np.linspace(.86,1.14,15);b=np.interp(y,t_[~np.isnan(in_)],in_[~np.isnan(in_)])
        d=np.clip(-z-b,0,None);print('  pelt closer',in_.round(3),d.max().round(3));X[k,2]=z+d*.6*u+.010*u;q['done'][k]=True
    g.last.append(close)
    def under():   # the skirt keeps under the pelt's leather behind
        q=g.e.sh[D];X=q['P'];k=np.flatnonzero(np.isin(a.pc(),[0,6,9])&(X[:,2]<0)&(X[:,1]>.80)&(X[:,1]<1.05)&(np.abs(X[:,0])<.2));r=np.hypot(X[k,0],X[k,2])+1e-6;t=np.where(a.pc()[k]==9,.022,.012)*np.clip((X[k,1]-.80)/.05,0,1)*np.clip((1.05-X[k,1])/.03,0,1);X[k,0]-=X[k,0]/r*t;X[k,2]-=X[k,2]/r*t;q['done'][k]=True
    g.last.append(under)
