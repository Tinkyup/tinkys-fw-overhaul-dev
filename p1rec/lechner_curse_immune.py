"""Owner 2026-12-08: "Lechner has burst effects, he should not be affected by curse". PID_レヒネル 強制スキル += the game's own hidden markers:
  SID_汚染無効: gauge gain x0, from cursed weapons and arts (0x6CD760 / 0x6CD880). SID_バースト無効: cannot Burst. Both as Eishet / Yanjin.
  SID_増強無効_バースト: no max-HP loss from a Burst count he already has (0x6DF11C).
Only the playable row; enemy Lechners unchanged. Backup bak_lechcurse/ (first run). Idempotent."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; F = G + 'Person.bin'; B = '/home/claude/p1rec/bak_lechcurse/Person.bin'; os.makedirs(os.path.dirname(B), exist_ok=True)
if not os.path.exists(B): shutil.copy(F, B)
ADD = ['SID_汚染無効', 'SID_バースト無効', 'SID_増強無効_バースト']; S = SK(G + 'Skill.bin'); assert all(a in S.rows for a in ADD)
P = SK(F); K = 'PID_レヒネル'; assert P.F[13][0].startswith('強制スキル'); cur = P.get(K, 13); add = [a for a in ADD if a not in cur]
if add: P.strs(K, 13, cur + add); P.save(F)
X, Y = SK(B), SK(F); assert len(X.rows) == len(Y.rows); print([(k, Y.F[j][0], X.get(k, j), Y.get(k, j)) for k in Y.rows if k for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)])
