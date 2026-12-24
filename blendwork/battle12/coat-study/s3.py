from s2 import *
P0={};SK=0
def tuck(key,s_,cols='345',rmin=.13):
    global SK;SK=s_<0;s_=abs(s_)
    s=scene(key);b=s.b;n,P,uv,f,a=b.sh[1];P0.setdefault(key,P.copy());P=P0[key].copy().astype(float)
    if s_:
        ii,w=b.W[1];nm=[b.name[i] for i in b.sl];sk=np.array([bool(re.search('__Sk_[%s]'%cols,n) or (SK and re.search('SkirtC|SkirtD|SkirtE|SkirtF',n))) for n in nm]);al=(w*sk[ii]).sum(1)
        cx=np.clip(P[:,0],-.1,.1);cz=-.02;dx,dz=P[:,0]-cx,P[:,2]-cz;r=np.hypot(dx,dz);r2=r-s_*al*np.maximum(r-rmin,0);k=r2/np.maximum(r,1e-6)
        m=al>0;P[m,0]=(cx+dx*k)[m];P[m,2]=(cz+dz*k)[m]
    b.sh[1]=(n,P.astype(P0[key].dtype),uv,f,a) if isinstance(b.sh[1],tuple) else [n,P.astype(P0[key].dtype),uv,f,a]
    s.moved=np.linalg.norm(P-P0[key],axis=1).max()
def coat(b,lim=None,rad=None,par=None,capsule=False):
    o={}
    for n in b.name:
        if m:=re.search('__(Mt|Rl|Rr)_0(\d)',n):
            e=o[n]={}
            if rad:e['cloth_radius']=[rad]
            if capsule:e['cloth_use_capsule']=[1]
            if lim:e['cloth_y_angle']=lim[m[1]][int(m[2])] if m[1] in lim and lim[m[1]].get(int(m[2])) else b.U[n].get('cloth_y_angle',[0,0])
            if par and m[2]=='0' and m[1]in par:e['cloth_param']=par[m[1]]
    return o
def mg(*a):
    o={}
    for x in a:
        for k,v in x.items():o.setdefault(k,{}).update(v)
    return o
def job(a):
    tag,key,s_,o,cl=a;tuck(key,s_);r=run((key,o,cl,4));return tag+f' mv{scene(key).moved*100:.0f}cm',r
if __name__=='__main__':
    C=('AttackC','IdleDStart');b=scene('x04').b
    J=[('t.25','x04',.25,{},C),('t.45','x04',.45,{},C),('t.45 leg.12','x04',.45,leg(.12,.13),C),('r.12','x04',0,coat(b,rad=.12),C),('t.25 r.08 leg.12','x04',.25,mg(leg(.12,.13),coat(b,rad=.08)),C),('t.45 r.08 leg.12','x04',.45,mg(leg(.12,.13),coat(b,rad=.08)),C),('t.45 r.12 leg.10','x04',.45,mg(leg(.1,.12),coat(b,rad=.12)),C),('t.7 r.08 leg.12','x04',.7,mg(leg(.12,.13),coat(b,rad=.08)),C)]
    with Pool(4) as p:
        for t,r in p.imap(job,J):show(t,r)
