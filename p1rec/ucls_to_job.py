"""Class abilities: move each unit's ability rows from Person 強制スキル to the designated class's 味方スキル (ally-only class
skills), gate them on a per-unit hidden marker, and exclude every other unit's rows per person (除外スキル).
Result: listed and active only while the unit is in its designated class."""
import sys,collections
sys.path.insert(0,'/home/claude/work72')
from sk import SK
G='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
P=SK(G+'Person.bin'); S=SK(G+'Skill.bin'); J=SK(G+'Job.bin')
units={}   # pid -> (rows, job marker)
for p in P.rows:
    if not p: continue
    f=P.get(p,13) or []
    rows=[s for s in f if s.startswith('SID_FW_ucls_') or s.startswith('SID_[e]FW_ucls_')]
    if rows:
        mk={m for r in rows for grp in (S.get(r,30) or []) for m in grp if 'FW_job_' in m or '専用' in m}
        assert len(mk)==1,(p,rows,mk)
        units[p]=(rows,mk.pop())
print(len(units),'units')
allrows=[r for rows,_ in units.values() for r in rows]
# 1. per-unit hidden marker; ability rows now require it instead of the class marker
TEMPLATE='SID_[e]FW_job_バトルマスター'
for p,(rows,mk) in units.items():
    pm='SID_[e]FW_pm_'+p[4:]
    if pm not in S.rows: S.clone(TEMPLATE,pm)
for p,(rows,mk) in units.items():
    pm='SID_[e]FW_pm_'+p[4:]
    for r in rows:
        req=S.get(r,30); new=[[pm if m==mk else m for m in grp] for grp in req]
        assert new!=req,(r,req)
        S.nested(r,30,new)
# 2. jobs: ability rows of the class's designated units -> 味方スキル
byjob=collections.defaultdict(list)
for j in J.rows:
    if not j: continue
    own=J.get(j,14) or []
    for p,(rows,mk) in units.items():
        if mk in own: byjob[j]+=rows
for j,rows in byjob.items():
    cur=J.get(j,15) or []
    J.strs(j,15,cur+[r for r in rows if r not in cur])
# 3. persons: marker instead of the rows; everyone else's rows excluded
for p,(rows,mk) in units.items():
    f=P.get(p,13); pm='SID_[e]FW_pm_'+p[4:]
    i=f.index(rows[0]); nf=[s for s in f if s not in rows]; nf.insert(i,pm)
    P.strs(p,13,nf)
    ex=P.get(p,14) or []
    P.strs(p,14,ex+[r for r in allrows if r not in rows and r not in ex])
S.save(G+'Skill.bin'); J.save(G+'Job.bin'); P.save(G+'Person.bin')
print('jobs changed',len(byjob),{j:len(v) for j,v in list(byjob.items())[:6]})
