"""CD_126: trousers of his paint-spattered lilac cloth with the dark red flames of his tabard at the side and a red bound hem, over his own dark boots; robe, tabard and leather skirt end over the thighs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,3,4]});a.drop([3])
    li=g.fabric(200,560,1100,700,size=240);red=g.fabric(1010,1290,1130,1330,size=40);fl=g.cut(1008,980,1122,1262,only=((66,36,48),70));bk=g.fabric(150,150,700,330,size=200);sil=g.fabric(760,1830,820,1880,size=30)
    p=a.pants('regular',li,hem=.60,decos=[a.emblem(fl,60,.735,.115,r=.095),a.emblem(fl,180,.735,.115,r=.095),a.field([(-125,.60),(305,.60),(305,.50),(-125,.50)],bk),a.teeth(9,.615,.585,.55,bk),a.zig(9,.605,.575,3,sil),a.ring(.500,9,red),a.ring(.528,3,red),a.seam(270,ink=(60,52,84))],under=[5,6])
    br=[7,*range(16,23),*range(31,38)];q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),br));c=np.array([.09,0,0]);d=q['P0'][v]-c;t=np.radians(48);q['P'][v]=np.c_[d[:,0]*np.cos(t)+d[:,2]*np.sin(t)+c[0]-.045,d[:,1]-.115,-d[:,0]*np.sin(t)+d[:,2]*np.cos(t)-.01];g.hang(D,v,{'Jnt_L_Leg1Twist':np.ones(len(v))});q['done'][v]=True   # his brushes in their roll, strapped to the thigh
    a.strap(.677,.052,red,[a.ring(.690,3,sil)],gap=.020)
    q=g.e.sh[D];nm=np.array([str(x) for x in q['bone']]);k=(q['W']*np.array(['__Ep_' in x or '__Bp_' in x for x in nm])[q['I']]).sum(1);v=np.flatnonzero((a.pc()==0)&(k>.02));lo=np.clip((1.0-q['P'][v,1])/.14,0,1)*.5*(q['P'][v,2]>-.05);l=np.clip(.5+q['P'][v,0]/.12,0,1)
    g.hang(D,v,{'Jnt_C_Hip':1-lo,'Jnt_L_Leg1Twist':lo*l,'Jnt_R_Leg1Twist':lo*(1-l)})   # the robe is a hand long below the belt now: hip and thighs carry it, its own cloth joints threw the corners about
