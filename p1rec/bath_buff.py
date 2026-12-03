"""Bath (thermae) effect skills buffed: positive combat/stat bonuses x3 (movement +1 each), penalties unchanged."""
import sys,re,struct
sys.path.insert(0,'/home/claude/work72')
from sk import SK
G='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
S=SK(G+'Skill.bin'); F=S.F; names=[f[0] for f in F]
COMB=[i for i in range(57,66)]; STAT=[i for i in range(75,86)]
MOVE=names.index('移動',75); VIS=names.index('視界',75)
log=[]
for k in list(S.rows):
    if not k or '効能' not in k or k.startswith('SID_[e]') or k=='SID_>効能スキル': continue
    ch={}
    for i in COMB+STAT:
        if F[i][1]!='s16': continue
        v=S.get(k,i)
        if v and v>0:
            nv=v+1 if i==MOVE else (v*2 if i==VIS else v*3)
            S.num(k,i,nv); ch[v]=nv
    args=S.get(k,3) or []
    if ch and args:
        new=[]
        for a in args:
            m=re.fullmatch(r'\+(\d+)',a)
            new.append('+%d'%ch[int(m.group(1))] if m and int(m.group(1)) in ch else a)
        if new!=args: S.strs(k,3,new)
        log.append('%s: %s  args %s -> %s'%(k,ch,args,new))
    elif ch: log.append('%s: %s (no args)'%(k,ch))
S.save(G+'Skill.bin'); print('\n'.join(log)); print(len(log))
