"""CD_133: his own trousers; the apron ends before the saddle's front edge, the cape above it with all its tails and ties (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc()
    a.closed(1)   # his trousers were open before, under the apron
    top=P[pc==41,1].min();be=[i for i in range(60,150) if (pc==i).any() and np.ptp(P[pc==i],0).max()<.045 and P[pc==i,2].mean()<-.02 and top-.16<P[pc==i,1].mean()<top]   # the string of beads behind hangs in a flatter bow above the saddle, every bead whole
    for i in be:v=np.flatnonzero(pc==i);q['P'][v,1]+=(top-P[v,1].mean())*.6;h=float(np.clip((-P[v,2].mean()+.02)/.14,0,1));nm=[str(b) for b in q['bone']];W={nm[b]:h*0+(1-h)*np.where(q['I'][v]==b,q['W'][v],0).sum(1) for b in np.unique(q['I'][v][q['W'][v]>0])};W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+h;m_={k:np.full(len(v),float(np.mean(x))) for k,x in W.items()};g.hang(D,v,m_);q['done'][v]=True
    print('BEADS',len(be),top)
    O_=edit(g.m).sh[D]['P0']
    def tie(i,end,tip=.09):   # each tie of the cape is taken up in its shaft; its golden point stays as it is: squeezed with the cape three of them had lost it (critics, 2026-12-30)
        v=np.flatnonzero((pc==i)&(q['drop']!=9));o=np.asarray(O_[v],float);m=np.asarray(q['P'][v],float).copy();y=o[:,1];y0,y1=y.min(),y.max();T=min(1.40,y1-.02);r=(T-end-tip)/max(T-y0-tip,.01);print('TIE',i,round(y0,2),round(y1,2),'->',end,round(r,2))
        if r>=1:return
        Y=np.where(y>=T,y,np.where(y>y0+tip,T-(T-y)*r,end+y-y0));yy=np.linspace(y0,y1,60);cen=lambda X,h:np.stack([np.array([np.average(X[:,k],weights=np.exp(-((h-t)/.02)**2)+1e-12) for t in yy]) for k in(0,2)],1);a=cen(o,y);t_=np.linspace(m[:,1].min(),m[:,1].max(),60)
        b=np.stack([np.array([np.average(m[:,k],weights=np.exp(-((m[:,1]-t)/.03)**2)+1e-12) for t in t_]) for k in(0,2)],1);k=np.clip((T-y)/.06,0,1);k=k*k*(3-2*k)
        for c,j in((0,0),(2,1)):c_=np.polyfit(m[:,1],m[:,c],2);lo_=m[:,1].min()+.10;f_=lambda h:np.where(h>lo_,np.polyval(c_,h),np.polyval(c_,lo_)+np.polyval(np.polyder(c_),lo_)*(h-lo_));z=f_(Y)+o[:,c]-np.polyval(np.polyfit(y,o[:,c],3),y);q['P'][v,c]=m[:,c]*(1-k)+z*k
        q['P'][v,1]=np.where(y>=T,m[:,1],Y);q['done'][v]=True
    for i,e_ in((13,.95),(14,.95),(19,.97),(22,1.06),(16,1.04)):tie(i,e_)
    def calm():   # the lowest joint of the cape's middle lies below its shorter end: turning on its own it folded two of the tails to spikes
        for sh,q in g.e.sh.items():
            nm=[str(x) for x in q['bone']]
            if 'Jnt_C_ClothCD1__Mt_11' in nm and 'Jnt_C_ClothCD1__Mt_10' in nm:
                i,j=nm.index('Jnt_C_ClothCD1__Mt_11'),nm.index('Jnt_C_ClothCD1__Mt_10');v=np.flatnonzero(((q['I']==i)&(q['W']>0)).any(1));W={}
                if not len(v):continue
                for c in range(q['W'].shape[1]):
                    for b in np.unique(q['I'][v,c]):k=nm[j if b==i else b];W[k]=W.get(k,0)+np.where(q['I'][v,c]==b,q['W'][v,c],0)
                g.e.weigh(sh,v,{b:w for b,w in W.items() if w.max()>1e-4})
    g.late.append(calm)
    g.last=[*getattr(g,"last",[]),lambda:a.onleg([1],.004,skin=False,band=(.72,.80))]   # specks of skin beside the opening
    g.last=[*g.last,lambda:a.lap([44],y0=1.0,out=.010,narrow=0),lambda:a.lap([11],y0=1.0,out=.018,narrow=0)]   # the apron short, down the belly to the saddle
