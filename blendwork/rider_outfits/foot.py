"""An outfit on foot, as after dismounting in battle: python3 foot.py CD_042y OUT.jpg [candidate.bfres.zst]
Standing, running and attacking in the common on-foot sword clips (AB_999MA_W1 or, for women, AB_999FA_W1: IdleLoop, RunLoop, Attack1), with its cloth, no mount."""
import sys
from tview import *
VIEWS=((35,8),(90,3),(180,8))
def foot(b,cn,fs,settle=150):
    sex=next(v[0] for k,v in plan().items() if k[0]==b.m);rc,_=clip('AB_999%sA_W1'%('F' if sex=='女' else 'M'),cn);n=len(rc.fr);c=Cloth(b);cape_groups(b,c);ks=np.arange(n);W=b.pose(rc,ks);A,E,R,T=cols(b,W);e=(np.zeros((0,3)),np.zeros((0,3)),np.zeros(0),np.zeros(0,int));o=[];want={int(f*(n-1)) for f in fs}
    for k in [0]*settle+list(range(n)):
        c.run(W[k],(A[k],E[k],R,T),e)
        if settle>0:settle-=1;continue
        if k in want:o.append((b.skin(c.out(W[k])),W[k][b.ix['Jnt_C_Hip'],:3,3]))
    return o
def panel(t):
    m,p,cn,f,nm=t;b=rider(m,p);v,c=foot(b,cn,[f])[0]
    return label(np.concatenate([picture(v,b,None,c+np.array([0,.05,0]),y,q,Wd=330,H=640,sc=330) for y,q in VIEWS],1),nm,20)
if __name__=='__main__':
    m,out=sys.argv[1:3];p=sys.argv[3] if len(sys.argv)>3 else None
    with Pool(3) as pool:r=pool.map(panel,[(m,p,'IdleLoop',.4,'Dismounted, standing'),(m,p,'RunLoop',.3,'Dismounted, running'),(m,p,'Attack1',.45,'Dismounted, attacking')],1)
    Image.fromarray(np.concatenate(r,1)).resize((1980,427)).save(out,quality=90)
