import sys,struct,json; sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/repo/fefw-editor')
from dump import load,key,cell
from isfile import IsFile
import fefw_core as core
J=json.load(open('/home/claude/repo/fefw-editor/job_ids.json',encoding='utf8'))
SK={'Counterflurry':'SID_多重反撃術','Dexterity Fend':'SID_技の大防御','Pursuit Defense':'SID_追撃防御','Defense Fend':'SID_守備の大防御',
    'Fierce Shield':'SID_猛盾','Strength Fend':'SID_力の大防御','Countershot':'SID_反撃射撃','Evasion':'SID_咄嗟の回避','Narrow Defense':'SID_直前防御',
    'Dark Moon':'SID_暗月','Magic Fend':'SID_魔防の大防御','Aegis':'SID_聖盾','Crit Defense':'SID_必殺守備','Pavise':'SID_大盾','Absolute Defense':'SID_絶対防御'}
SETS={'sword':('Counterflurry','Dexterity Fend'),'lance':('Pursuit Defense','Defense Fend'),'axe':('Fierce Shield','Strength Fend'),
      'bow':('Countershot','Evasion'),'mbow':('Countershot','Narrow Defense'),'gauntlet':('Counterflurry','Evasion'),
      'black':('Dark Moon','Magic Fend'),'white':('Aegis','Crit Defense'),'armored':('Pavise','Absolute Defense'),'mounted':('Narrow Defense','Crit Defense')}
TIE={'JID_覚者':'white','JID_トルバドール':'white','JID_トルバドール下馬':'white','JID_ジ・アヴァタール':'black','JID_ローグ':'sword','JID_レンジャー':'bow','JID_トリックスター':'sword'}
p="/home/claude/out_mod/My Fortune's Weave Mod/romfs/GameData/Job.bin"
raw=open(p,'rb').read(); F2=IsFile(raw); assert F2.encode()==raw
f,sc=load(p); inst=sc.inst[0]; t=sc.types[inst['type']]; F={}
for x in t['fields']: F.setdefault(x[0],x)
W={'剣':'sword','槍':'lance','斧':'axe','弓':'bow','格闘':'gauntlet','黒魔':'black','白魔':'white'}
rowkeys=[key(f,inst['rows']+t['rs']*r) for r in range(inst['count'])]
def mounted_of(k):
    base=k.replace('下馬','')
    o=inst['rows']+t['rs']*rowkeys.index(base)
    return cell(f,o,F['騎兵'])>0 or cell(f,o,F['飛行'])>0, o
plan=[]
for r,k in enumerate(rowkeys):
    if not (13<=r<=90 or k in('JID_天翼騎士','JID_天翼騎士下馬')): continue
    o=inst['rows']+t['rs']*r; rk=cell(f,o,F['ランク'])
    if rk<2: continue
    mnt,ob=mounted_of(k)
    armored=cell(f,ob,F['重装'])>0
    w={v:cell(f,ob,F[n]) for n,v in W.items()}; best=max(w.values())
    prim=TIE.get(k) or next(v for v in ('black','white','bow','sword','lance','axe','gauntlet') if w[v]==best and best>0) if best>0 else None
    if armored: cat='armored'
    elif mnt and prim in('black','white') and w[prim]>max(w[v] for v in ('sword','lance','axe','bow','gauntlet')): cat=prim
    elif mnt and prim=='bow': cat='mbow'
    elif mnt: cat='mounted'
    else: cat=prim
    skills=SETS[cat][:1] if rk==2 else SETS[cat]
    plan.append((r,k,J.get('%08x'%core.id_hash(k),{}).get('en',''),rk,cat,skills))
fo=F['敵軍スキル'][3]
for r,k,en,rk,cat,skills in plan:
    o=inst['rows']+t['rs']*r
    assert struct.unpack_from('<H',F2.data,o+fo)[0]==0 and (o+fo+8) not in F2.ptr
    at=F2.append(bytes(16*len(skills)))
    for j,s in enumerate(skills): F2.set_ptr(at+16*j,('s',SK[s]))
    struct.pack_into('<HH',F2.data,o+fo,len(skills),16)
    F2.set_ptr(o+fo+8,('d',at))
open('/home/claude/enemy/Job.bin','wb').write(F2.encode())
for x in plan: print(x[0],x[2] or x[1],'rank',x[3],x[4],list(x[5]))
