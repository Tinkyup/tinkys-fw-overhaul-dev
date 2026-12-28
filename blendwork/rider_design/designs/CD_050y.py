"""CD_050y: the blue gown and its white pleats end on the thigh under the gold hip wings; blue riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bl=g.fabric(300,1400,480,1800,size=130);gold=g.fabric(2090-60,560,2040,700,size=30);fl=g.cut(163,1918,707,1994,key=(78,132,218),tol=60,soft=20);wh=g.fabric(1470,1060,1560,1200,size=50);gold=g.fabric(840,860,980,920,size=50)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    q=g.e.sh[D];P=q['P0'];col=pictures(g.m)['BC'];n_=len(col);uv=q['uv'];C=col[np.clip((uv[:,1]*n_).astype(int),0,n_-1),np.clip((uv[:,0]*col.shape[1]).astype(int),0,col.shape[1]-1),:3].astype(int);cloth=(C[:,2]>C[:,0]+25)|(C.min(1)>150)&(np.ptp(C,1)<40)
    g.e.cover(D,np.flatnonzero((a.pc()==0)&(np.abs(P[:,0])<.50)&(g.e.on(D,'Arm|Hand|Finger|Wrist|Elbow')<.1)&np.where(P[:,2]<-.02,cloth&(P[:,1]<1.02)|(P[:,1]<.88),cloth&(P[:,1]<.985)|(P[:,1]<.86))))
    g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,2]>0)&(np.abs(P[:,0])>.035)&(np.abs(P[:,0])<.21)&(P[:,1]<.860+.92*np.abs(P[:,0]))))   # what was left of the old skirt under the belt's edge
    H=.725;hem=lambda x:H+.030+.05*np.exp(-(x/32.)**2)+.125*np.exp(-((180-x)/48.)**2);fr=a.frieze(fl,H+.075,H+.045,r=.21)
    S=[a.skirt(wh,H,top=1.03,front=.05,back=.125,flare=.17,lift=.003,name='petticoat',on=[],pleats=30,depth=.005,decos=[a.pleats(30,.98,H+.01,(150,150,170))])]
    S+=[a.skirt(bl,hem,top=1.05,name='skirt right',span=(36.,180.),side=(-1,),flare=.18,lift=.012,on=[],pleats=14,depth=.005,decos=[a.pleats(14,1.0,H+.09,(24,60,130)),fr])]
    S+=[a.skirt(bl,hem,top=1.05,name='skirt left',span=(36.,180.),side=(1,),flare=.18,lift=.012,on=[],pleats=14,depth=.005,decos=[a.pleats(14,1.0,H+.09,(24,60,130)),fr])]
    a.frame([5,6],(.13,1.10,0.),.60,12)   # the gold wings of the hips, smaller, as one piece with the hip
    a.asis([0],out=.003,parts=S,gap=.005,step=.003)   # her golden belt and laced waist as the game made them, the skirts under them
    P=q['P0'];X=q['P'];v=np.flatnonzero(np.isin(a.pc(),[1,2])&(np.abs(P[:,0])>.30)&(P[:,1]<1.20));A0=np.c_[np.sign(P[v,0])*.33,np.full(len(v),1.17),np.full(len(v),-.07)];d=P[v]-A0;t=np.clip((np.linalg.norm(d,axis=1)-.05)/.10,0,1)[:,None];X[v]=A0+d*(1-.62*t);q['done'][v]=True   # the long ends of the sleeves, a hand long: they went through skirt and saddle
