"""The game's tier groups (0x6FF85C): rows in table order; 習得優先 0 = no group and breaks the run; otherwise a row
joins the previous row's group when its 習得優先 is >= the previous one's. In a group only the highest tier stays on a
unit. Lists every group whose members do not share one 名前."""
import sys
sys.path.insert(0, '/home/claude/work72')
from sk import SK
sys.path.insert(0, '/home/claude/p1rec')
from skill_family import famkey
def groups(S):
    out = []; prev = 0xff; cur = None
    for k in S.rows:
        if not k: continue
        p = S.get(k, 12)
        if p == 0: prev = 0xff; cur = None; continue
        if cur is not None and prev <= p: cur.append(k)
        else: cur = [k]; out.append(cur)
        prev = p
    return out
def bad(S):
    return [g for g in groups(S) if len({famkey(S, k) for k in g}) > 1 or [S.get(k, 12) for k in g] != sorted(set(S.get(k, 12) for k in g))]
if __name__ == '__main__':
    for tag, p in (('vanilla', '/home/claude/gd/x/GameData/Skill.bin'), ('mod', sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin')):
        S = SK(p); b = bad(S); print(tag, 'groups', len(groups(S)), 'mixed', len(b))
        for g in b: print('   ', [(k[4:], S.get(k, 12), S.get(k, 8)) for k in g])
