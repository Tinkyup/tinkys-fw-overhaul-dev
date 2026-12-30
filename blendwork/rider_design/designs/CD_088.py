"""CD_088: his own tunic with its corded hem; only behind, where the raised back of the saddle came through, it ends higher"""
from atelier import *
def build(g):
    a=A(g);q=g.e.sh[g.shape];P=q['P'];v=np.flatnonzero(((a.pc()==5)|(a.pc()==0)&(P[:,2]<-.03)&((q['W']*((q['I']>=4)&(q['I']<=11))).sum(1)>.3))&(P[:,1]<1.0));   # the skirt with the panel on it
    P[v,1]+=.42*(1.0-P[v,1])*np.clip((-.03-P[v,2])/.08,0,1);q['done'][v]=True
    x=np.abs(P[:,0]);v=np.flatnonzero((a.pc()==0)&(P[:,2]>.112)&(x<.09)&(P[:,1]<.96));P[v,1]+=.55*(.96-P[v,1])*np.clip((.09-x[v])/.02,0,1);q['done'][v]=True   # the middle in front ends before the horn of the saddle
    a.closed(8,lo=.86,hi=1.0,f=a.clothof(8,.55,.76).dyed((58,47,80)))   # the trousers end where the tunic hid them: closed to the waist
    a.drop([62,63,*range(34,62)])   # the two tasselled bands before stood out over the lap, on the skirt's joints and on the thighs alike
    g.last=[*getattr(g,'last',[]),lambda:a.rides([0,5])]
    g.last.append(lambda:g.e.cover(g.shape,np.flatnonzero(np.isin(a.pc(),[0,5])&(g.e.sh[g.shape]['P'][:,2]<-.06)&(np.abs(g.e.sh[g.shape]['P'][:,0])>.10)&(g.e.sh[g.shape]['P'][:,1]<.90))))   # the corner behind the thigh hung as a scrap of its own
