"""Saves: Orchel's Predictive Sense and Theodora's Direct Hit raised to the tier their level has reached
(Lv 20+ -> +, Lv 35+ -> ++), in the learned pool and the equipped lists, in every copy of the unit."""
import sys,struct,os,shutil
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude/work72')
import fefw_core as core
h=core.id_hash
JOBS={h('PID_オルヘル'):'SID_夜光',h('PID_セオドラ'):'SID_直撃'}
SRC='/home/claude/out175/000'; BAK='/home/claude/p1rec/savebak_givetiers'; os.makedirs(BAK,exist_ok=True)
for fn in sorted(os.listdir(SRC)):
    fp=os.path.join(SRC,fn)
    if not os.path.isfile(fp) or fn.endswith('.bak') or fn in('Global','Auto - Copy'): continue
    raw=open(fp,'rb').read(); p=bytearray(core.unpack(raw)); n=0; note=[]
    for st in sorted(core.SaveTree.read(p)._u_starts,reverse=True):
        f=core.SaveFile(p); u=f.unit_at(st)
        if u.person not in JOBS: continue
        base=JOBS[u.person]; lv=p[u.level_off]
        want=base+('＋＋' if lv>=35 else '＋' if lv>=20 else '')
        tiers=[h(base),h(base+'＋'),h(base+'＋＋')]; w=h(want)
        for s in (6,2):
            f=core.SaveFile(p); u=f.unit_at(st); ids=core.skill_list(f,u,s)
            if not any(t in ids for t in tiers): continue
            new=[]
            for i in ids:
                j=w if i in tiers else i
                if j not in new or j!=w: new.append(j)
            if new!=ids: p=bytearray(core.with_skill_list(f,u,s,new)); n+=1
        note.append((base,lv,want))
    if n:
        if not os.path.exists(os.path.join(BAK,fn)): shutil.copy2(fp,os.path.join(BAK,fn))
        core.SaveTree.read(p); core.SaveFile(p).units(); open(fp,'wb').write(core.pack(raw,p))
    print(fn,'lists changed',n,sorted(set(note)),flush=True)
