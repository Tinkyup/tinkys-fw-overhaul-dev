"""How much of each outfit's lower half (skirt, train, trousers; capes left out) lies inside the mount: python3 legs.py OUT.pkl [regex 'body|armour'].
Share of its pixels, from the sides, front and back, that are hidden up to 25 cm under the mount or its armour, and the area seen (dm2)."""
import os,sys
os.environ.setdefault('CAPE_CACHE','/tmp/w/geolegs/')
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../cape_horses'))
import run
run.VIEWS=[(90,0),(270,0),(40,10),(320,10),(180,5),(140,15),(220,15)]
from survey import *
import survey
from choose import TUNE_FOR,MCOL
UP=re.compile(r'Spine|Mant|Clav|Arm|Hand|Finger|Thumb|Index|Middle|Ring|Pinky|Neck|Head|Cape|Shoulder|Bust|Breast|Hair|Weapon')
def lower(b,c):
    """per bone: 1 = lower half; a cloth joint follows the bone its group hangs from"""
    o=np.zeros(len(b.name),bool)
    for i,n in enumerate(b.name):
        k=i
        while k>=0 and 'Cloth' in b.name[k]:k=b.par[k]
        o[i]=k>=0 and not UP.search(b.name[k]) and bool(re.search(r'Hip|Leg|Thigh|Knee|Foot|Toe|Skirt|Apron|Ankle|Train',b.name[k]))
    for g in cape_groups(b,c):o[c.i[c.gid==g]]=False
    return o
def faces(b,c):
    b.prep();w=(b.Wt*lower(b,c)[b.sl][b.I]).sum(1);return b.F[(w[b.F]>.5).all(1)]
def one(t):
    (m,arm),(sex,a,w,h,u)=t
    if arm not in MCOL:return t[0],None
    if arm+'a' in ARMS:arm+='a'
    try:b=body(m)
    except FileNotFoundError:return t[0],None
    c=Cloth(b);F=faces(b,c)
    if not hasattr(b,'_low'):v,i=np.unique(F,return_inverse=True);b._cs=(cape_groups(b,c),F,v,i.reshape(-1,3));b._low=1
    s=aset(a+'_'+w,'IdleLoop');tu=TUNE_FOR(m)
    try:x=case(m,h,arm,s,'IdleLoop',mcol=MCOL[t[0][1]] if tu else None,tune=tu)
    except FileNotFoundError as e:return t[0],None
    return t[0],x and np.mean(x,0).tolist()
if __name__=='__main__':
    P=plan();T=sorted((k,v) for k,v in P.items() if re.search(sys.argv[2] if len(sys.argv)>2 else r'CD_(290|298|279)$','|'.join(k)))
    with Pool(4) as p:R={k:v for k,v in p.imap_unordered(one,T,chunksize=3) if v}
    pickle.dump((P,R),open(sys.argv[1],'wb'));o=collections.defaultdict(list)
    for (m,a),v in R.items():o[m].append(v)
    for m,v in sorted(o.items(),key=lambda x:-np.mean([y[0] for y in x[1]])):
        u=next(P[k][4] for k in P if k[0]==m);print(m,np.mean(v,0).round(1),u[:3],len(u))
