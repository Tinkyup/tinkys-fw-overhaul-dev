"""Every caped body on every horse class: python3 survey.py OUT.pkl [mod.py] (a module may give MCOL[armour] = {horse bone: [radius, length, axis]} and OVR[body] = cloth records)."""
import sys,pickle,collections,importlib.util,time,numpy as np
from multiprocessing import Pool
from run import *
def look():return pickle.load(open(W_+'looks.pkl','rb'))
def aset(a,cn):
    """clip set that holds this clip: own set, own set without weapon, then the common riding sets"""
    s,w=a.rsplit('_',1);x=s[-2:]
    for t in(s,'AB_998'+x,'AB_999'+x):
        for v in(w,'W0'):
            try:find('Animation/AB/%s/%s/%s_%s_%s.bfres.zst'%(t[3:],v,t,v,cn));return t+'_'+v
            except FileNotFoundError:pass
def cases():
    """{(body, clip set, horse, armour): [(unit, class, form)]}, one weapon per body and class"""
    U,J,X=look();o=collections.OrderedDict();seen=set()
    for (u,j,f,w),l in X.items():
        if l['体モデル'] in('null','') or not l['馬モデル'].startswith('BD_266'):continue
        b=l['体モデル'];b=b.split('#')
        b=b[0] if len(b)==1 else b[0]
        a=l['anim'].rsplit('_',1)[0];o.setdefault((l['体モデル'],l['sex'],a,l['馬モデル'],l['馬衣装1']),{}).setdefault(w,[]).append((u,j,f))
    return o
def bname(m,sex):
    m=re.sub(r'\s*\(-\w+\)','',m).strip();return m.replace('#','a' if sex=='男' else 'b')
CLIPS=('IdleLoop','RunLoop','AttackC')
MOD=None
def load(p):
    global MOD
    if p:
        s=importlib.util.spec_from_file_location('fixmod',p);MOD=importlib.util.module_from_spec(s);s.loader.exec_module(MOD)
ALSO={'CD_105':'CD_104','CD_162':'CD_144'} # outfits missing from looks.pkl: posed like a unit of the same body type and riding sets
def plan(every=False):
    """one anim set per body and armour: {(body, armour): (sex, anim, weapon, horse, [units])}"""
    o={}
    for (m,sex,a,h,arm),ws in cases().items():
        if sex=='男' and a[-2]=='F':continue
        k=(bname(m,sex),arm.split('#')[0]);w='W1' if 'W1' in ws else sorted(ws)[0];u=sorted({x[0] for v in ws.values() for x in v})
        a=a.split('|')[-1]
        if a[3:6] not in('998','999','991','992') and k in o:o[k][4]=sorted(set(o[k][4])|set(u));continue
        o[k]=[sex,a,w,h,sorted(set(u)|set(o[k][4] if k in o else []))]
    for m,q in ALSO.items():
        for (n,arm),v in list(o.items()):
            if n==q:o.setdefault((m,arm),v[:4]+[[]])
    return o
def work(t):
    (m,arm),(sex,a,w,h,u)=t;r={}
    if m in NOCAPE:return t[0],None
    try:b=body(m)
    except FileNotFoundError:return t[0],None
    if not cape_groups(b,Cloth(b)):NOCAPE.add(m);return t[0],None
    if arm+'a' in ARMS:arm=arm+('a' if sex=='男' else 'b')
    ovr=MOD.OVR.get(m) if MOD else None;tf=getattr(MOD,'TUNE_FOR',None);tn=tf(m) if tf else getattr(MOD,'TUNE',None)
    if tf and not tn:return t[0],None
    mc=MOD.MCOL.get(arm) if MOD else None
    for cn in CLIPS:
        s=aset(a+'_'+w,cn)
        if not s:continue
        try:x=case(m,h,arm,s,cn,ovr,mc,tune=tn)
        except FileNotFoundError as e:r[cn]=str(e);continue
        if x is not None:r[cn]=x
    return t[0],r
ARMS=set();NOCAPE=set()
if __name__=='__main__':
    t0=time.time();load(sys.argv[2] if len(sys.argv)>2 else None);P=plan();T=sorted(P.items(),key=lambda x:x[0])
    if len(sys.argv)>3:T=[t for t in T if re.search(sys.argv[3],t[0][0]+'|'+t[0][1])]
    with Pool(4) as p:R=dict(p.imap_unordered(work,T,chunksize=6))
    R={k:v for k,v in R.items() if v};pickle.dump((P,R),open(sys.argv[1],'wb'));print(len(T),'cases',len(R),'caped',round(time.time()-t0),'s')
    miss={x for v in R.values() for x in v.values() if isinstance(x,str)};print('missing',miss)
