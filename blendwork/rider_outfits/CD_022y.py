"""Theodora (CD_022y), rider version. The long pink skirt becomes two coat-tails over the thighs that end above the knee, open behind; the bone
plates down its back stop at the seat, and the front panel is shorter and lies on the saddle. Her legs already have leggings and greaves."""
import sys
from rideredit import *
def build(out):
    e=Edit('CD_022y');n='CD_022y_Dress__Mat_Dress';q=e.sh[n];pc=e.pieces(n);P0=q['P0'];skirt=np.flatnonzero(pc==0)
    assert np.allclose(P0[skirt].min(0),(-.4,.08,-.33),atol=.012) and np.allclose(P0[skirt].max(0),(.4,1.,.08),atol=.012)
    # the skirt is pleated: its texture layout is the flat pattern, two fans (outside and lining) round (.306-+.008, -.10 / .25), 55 degrees each way
    uv=q['uv'][skirt];p=P0[skirt];want=.08+(.95-p[:,1])/2.48;side=np.where(p[:,0]>=0,1,-1)
    lining=np.where(np.abs(uv[:,0]-.306)<.03,np.abs(uv[:,1]-want-.35)<np.abs(uv[:,1]-want),(uv[:,0]-.306)*side<0)
    du=np.where(lining,.314,.298)-uv[:,0];dv=uv[:,1]+np.where(lining,-.25,.10);phi=np.degrees(np.abs(np.arctan2(du,dv)));height=.95-(np.hypot(du,dv)-.18)*2.48
    e.trousers(n,skirt,([.08,.95],[.42,.95]),([.42,.60,.80,.90],[.125,.122,.118,.112]),span=(70,300),shin=False,hang=.20,out=.03,sheet=(180-phi/55*180,height,lining))
    spine=(np.abs(P0[:,0])<.075)&(P0[:,2]<-.14)&(pc!=0)&(P0[:,1]<1.02)&(e.on(n,'Hip|Skirt|Sk_')>.8)
    low=np.array([P0[pc==k][:,1].min() for k in range(pc.max()+1)])[pc];shorts=pc==20
    e.hide(n,np.flatnonzero(spine&~shorts&(low<.80)))
    a=next(k for k in e.sh if (e.on(k,'Ap_').max()>.9) and 'hadow' not in k);A=e.sh[a]['P0']
    ap=np.flatnonzero((e.on(a,'Ap_|Hip')>.6)&(A[:,1]<.95)&(np.abs(A[:,0])<.13)&(A[:,2]>.06))
    e.swing(a,ap,(0,.95,.09),(.85,.45,.8),25)
    e.shadow(n)
    print(a,len(ap),'faces collapsed',e.save(out));return e
if __name__=='__main__':build(sys.argv[1])
