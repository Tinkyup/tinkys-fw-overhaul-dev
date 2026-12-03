"""Owner 2026-12-01 ("you can give them a number"): Person.bin 通し番号 (roster number) for the two added recruits that
had 0: PID_フォトナ (Fortuna) -> 89 (next after the mod's 78-88), PID_マーナ (Maria) -> 76 (free; she had it briefly on
2026-11-25). Both unused and below the game's highest roster number 105. Backup p1rec/Person.before_fmserial.bin."""
import sys, os, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'; B = '/home/claude/p1rec/Person.before_fmserial.bin'
if not os.path.exists(B): shutil.copy(G, B)
NEW = {'PID_フォトナ': 89, 'PID_マーナ': 76}
P = SK(G)
used = {P.get(k, 2): k for k in P.rows if k and (P.get(k, 2) or 0) and k not in NEW}
for k, v in NEW.items(): assert v not in used, (k, v, used.get(v))
for k, v in NEW.items(): P.num(k, 2, v)
P.save(G)
Q = SK(G); A = SK(B)
print({k: Q.get(k, 2) for k in NEW})
diff = [(k, j) for k in Q.rows for j in range(len(Q.F)) if Q.get(k, j) != A.get(k, j)]
print('cells changed', diff)
