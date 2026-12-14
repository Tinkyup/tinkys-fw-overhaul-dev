"""Credna can use Repair in any class (owner 2026-12-14: "Make Credna always able to use repair no matter what class he is").
Person.bin PID_クレール 強制戦技 (forced commands, field 17) gets SID_FW_修理. The unit menu's command list (0x856AA0) also reads
the person's command list, so the command shows whatever Credna's class is (checked in Eden with a test Person.bin: Kai as
Caladrius and as Blacksmith; one entry only when the class has Repair too). Units already in a save need no change.
Backup p1rec/bak_crednarepair/Person.bin before the first run; idempotent; the result is compared with the backup (only this
cell may differ). Run AFTER joingear_1214.py (that script rebuilds Person.bin from its own backup)."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec', '/home/claude/work33'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'
BK = '/home/claude/p1rec/bak_crednarepair/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Person.bin'): shutil.copy2(G, BK + 'Person.bin')
P = SK(G); assert P.F[17][0] == '強制戦技' and P.F[17][1] == 'data[]', P.F[17]
cur = list(P.get('PID_クレール', 17) or [])
if 'SID_FW_修理' not in cur:
    P.strs('PID_クレール', 17, cur + ['SID_FW_修理']); P.save(G)
B, N = SK(BK + 'Person.bin'), SK(G)
assert sorted(B.rows) == sorted(N.rows)
diff = [(k, i) for k in N.rows for i in range(len(N.F)) if B.get(k, i) != N.get(k, i)]
print('cells changed vs backup:', diff, '->', N.get('PID_クレール', 17))
assert diff in ([], [('PID_クレール', 17)]), diff
