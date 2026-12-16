"""Generate the whole-roster field and reference matrices for the Lind audit."""
from lind_data import *
from collections import Counter
import csv,re,msbtx
V=Path('/mnt/user-data/uploads/131072/romfs')
out=ROOT/'deliver195/Lind coverage'
out.mkdir(parents=True,exist_ok=True)
def emit(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
def matrix(name,sk,keys):
    cols=[[sk.get(k,j) for k in keys] for j in range(len(sk.F))]
    emit(name,[['field','name','populated','distinct',*keys]]+[[j,sk.F[j][0],sum(map(bool,col)),len(set(map(str,col))),*col] for j,col in enumerate(cols)])
    for j,col in enumerate(cols):
        if not col[-1] and sum(map(bool,col))>=75:print(name,'uncommon blank',j,sk.F[j][0],sum(map(bool,col)))
p=SK(SRC/'GameData/Person.bin')
v=SK(V/'GameData/Person.bin')
keys=[k for k in p.rows if k and p.get(k,2) and p.get(k,20)]
assert len(keys)==90 and keys[-1]==PID
codes=[p.get(k,1) for k in keys]
matrix('Person',p,keys)
matrix('Profile',SK(SRC/'GameData/Profile.bin'),[p.get(k,21) for k in keys])
def rates(t,k):return [t.get(k,j) for j in range(87,96)]
growth=[['Player','Source','Original','Mod','Change']]
for k in keys:
    base=k if k in v.rows else k.replace('PID_FW_','PID_')
    a=rates(v,base) if base in v.rows else []
    b=rates(p,k)
    growth.append([k,base,a,b,[y-x for x,y in zip(a,b)]])
emit('Growth',growth)
skills=SK(SRC/'GameData/Skill.bin')
jobs=SK(SRC/'GameData/Job.bin')
items=SK(SRC/'GameData/Item.bin')
supports=SK(SRC/'GameData/Reliance.bin')
from command_state import inspect
variables={r[0]:sec for sec,r in inspect((SRC/'GameData/Variable.bin').read_bytes())[3].values()}
learn=IsFile((SRC/'GameData/Growth.bin').read_bytes())
overview=[['ID','Code','Serial','Growth total','Class','Level','Items','Forced skills','Lv lessons','Rank lessons','Support width','Dual Wield','Rev Up','Unresolved links']]
for k in keys:
    missing=[]
    for obj,links in [(jobs,[p.get(k,7)]),(items,p.get(k,11)),(skills,p.get(k,13)),(supports,[p.get(k,20)])]:
        missing.extend(a for a in links if a and a not in obj.rows)
    lv=[];rank=[]
    for name in p.get(k,12):
        if name=='LID_汎用':continue
        h=learn.find_label(name)
        if h is None:missing.append(name);continue
        start=learn.target(h+32)[1]
        for x in range(start,start+u(learn,h+18)*72,72):
            level,kind,req=learn.data[x+32:x+35]
            if x+40 not in learn.ptr:continue
            ability=learn.target(x+40)[1]
            if ability not in skills.rows:missing.append(ability)
            if level:lv.append((level,ability))
            else:rank.append((kind,req,ability))
    overview.append([k,p.get(k,1),p.get(k,2),sum(rates(p,k)),p.get(k,7),p.get(k,33),p.get(k,11),p.get(k,13),lv,rank,len(supports.get(p.get(k,20),0)),variables.get(k+'_D'),variables.get(k+'_R'),missing])
emit('Roster',overview)
assert not overview[-1][-1] and all(r[-4:-1]==[90,'状況','限定'] for r in overview[1:])
ids={'PID':keys,'RID':[p.get(k,20) for k in keys],'profile':[p.get(k,21) for k in keys],
     'LID':[p.get(k,12)[-1] if p.get(k,12) else None for k in keys],'actor':codes,
     'name':[p.get(k,0) for k in keys],'asset':[p.get(k,137) for k in keys]}
report=[['tree','file','ref','covered',*codes]]
def record(tree,rel,typ,counts):
    if any(counts):
        report.append([tree,str(rel),typ,sum(map(bool,counts)),*counts])
        if not counts[-1] and (sum(map(bool,counts))>=70 or all(counts[-3:-1])):print('gap',tree,rel,typ,sum(map(bool,counts)))
for tree,root in [('update',V),('mod',SRC)]:
    bins=list((root/'GameData').rglob('*.bin'))
    print(tree,len(bins),flush=True)
    for file in sorted(bins):
        data=file.read_bytes()
        for typ,names in ids.items():
            record(tree,file.relative_to(root),typ,[data.count(n.encode()+b'\0') if n else 0 for n in names])
    for lang in ('USen','CNzh'):
        messages=sorted((root/'Msg'/lang).rglob('*.msbt.zst'))
        print(tree,lang,len(messages),flush=True)
        for file in messages:
            m,_=msbtx.load(str(file))
            cnt=Counter(a.rstrip('09') for k in m.labels for a in k.split('_'))
            record(tree,file.relative_to(root),'label',[cnt[k] for k in codes])
emit('References',report)
print('completed',len(report)-1)
