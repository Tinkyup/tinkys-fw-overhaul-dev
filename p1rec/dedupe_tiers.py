"""Saves: a unit keeps only the highest tier it owns of each ability line (X / X＋ / X＋＋), in the learned pool and in
the equipped lists, in every copy of the unit (army + snapshots). Lines are matched by ID (trailing ＋ stripped), same
kind, and only rows with a learn priority (習得優先 > 0) count, so burst-only and weapon variants (priority 0) stay."""
import sys,struct,os,shutil,json
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude/work72')
import fefw_core as core
from sk import SK
S=SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin')
P=SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'); PH={core.id_hash(k):k for k in P.rows}
H={core.id_hash(k):k for k in S.rows}; PRI={k:S.get(k,12) for k in S.rows}; KIND={k:S.get(k,8) for k in S.rows}
def fam(i):
    k=H.get(i)
    if not k or k.startswith('SID_[e]') or PRI[k]<=0: return None
    return (k.rstrip('＋'),KIND[k])
def best_of(all_ids):
    b={}
    for i in all_ids:
        f=fam(i)
        if f and (f not in b or PRI[H[i]]>PRI[H[b[f]]]): b[f]=i
    return b
def clean(ids,best):
    out=[]
    for i in ids:
        f=fam(i); j=best[f] if f and f in best and PRI[H[best[f]]]>PRI[H[i]] else i
        if j not in out: out.append(j)
        elif j==i and i in out and fam(i) is None: out.append(i)   # keep unrelated duplicates as they were
    return out
SRC='/home/claude/out175/000'; BAK='/home/claude/p1rec/savebak_tiers'; os.makedirs(BAK,exist_ok=True)
SECS=(1,2,4,6)
log={}
for fn in sorted(os.listdir(SRC)):
    fp=os.path.join(SRC,fn)
    if not os.path.isfile(fp) or fn.endswith('.bak') or fn in('Global','Auto - Copy'): continue
    raw=open(fp,'rb').read(); p=bytearray(core.unpack(raw)); n=0; who=set()
    starts=sorted(core.SaveTree.read(p)._u_starts,reverse=True)
    for st in starts:
        f=core.SaveFile(p); u=f.unit_at(st)
        allids=[i for s in SECS for i in core.skill_list(f,u,s)]; best=best_of(allids)
        for s in sorted(SECS,reverse=True):
            f=core.SaveFile(p); u=f.unit_at(st); ids=core.skill_list(f,u,s); new=clean(ids,best)
            if new!=ids:
                p=bytearray(core.with_skill_list(f,u,s,new)); n+=1; who.add(PH.get(u.person,'?')[4:])
    if n:
        if not os.path.exists(os.path.join(BAK,fn)): shutil.copy2(fp,os.path.join(BAK,fn))
        core.SaveTree.read(p); core.SaveFile(p).units()
        open(fp,'wb').write(core.pack(raw,p))
    print(fn,'unit copies',len(starts),'lists changed',n,len(who),'units',flush=True); log[fn]=sorted(who)
json.dump(log,open('/home/claude/p1rec/dedupe_tiers_log.json','w'),ensure_ascii=False)
