"""Class abilities, second layout: rows move from Job 味方スキル to Job 所持スキル (what the class-ability list shows), and every
Person that is not the owner excludes them (one shared 除外スキル array for persons that had none)."""
import sys,collections,struct
sys.path.insert(0,'/home/claude/work72')
from sk import SK
G='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
P=SK(G+'Person.bin'); S=SK(G+'Skill.bin'); J=SK(G+'Job.bin')
isrow=lambda s: s.startswith('SID_FW_ucls_') or s.startswith('SID_[e]FW_ucls_')
allrows=[]; n=0
for j in J.rows:
    if not j: continue
    al=J.get(j,15) or []; mine=[s for s in al if isrow(s)]
    if not mine: continue
    J.strs(j,15,[s for s in al if not isrow(s)])
    own=J.get(j,14) or []; J.strs(j,14,own+[s for s in mine if s not in own]); n+=1
    for s in mine:
        if s not in allrows: allrows.append(s)
print('jobs',n,'rows',len(allrows))
owners={p for p in P.rows if p and any(s.startswith('SID_[e]FW_pm_') for s in (P.get(p,13) or []))}
print('owners',len(owners))
K=P.K; es=16; off=P.F[14][3]
shared=K.append(bytes(es*len(allrows)))
for k,s in enumerate(allrows): K.set_ptr(shared+es*k,('s',s))
a=b=0
for p in list(P.rows):
    if not p or p in owners: continue
    o=P.o(p)+off; cnt=struct.unpack_from('<H',K.data,o)[0]
    if cnt==0:
        struct.pack_into('<HH',K.data,o,len(allrows),es); K.set_ptr(o+8,('d',shared)); a+=1
    else:
        ex=P.get(p,14); P.strs(p,14,ex+[r for r in allrows if r not in ex]); b+=1
print('persons sharing the list',a,'merged',b)
J.save(G+'Job.bin'); P.save(G+'Person.bin')
