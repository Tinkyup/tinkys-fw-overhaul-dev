"""Owner 2026-12-02: give Solel Dagda's other two crowns (Dagda has Revival, Earth and Augur; Solel had only Augur).
PID_ソレル forced skills += SID_再生の天冠 (Diadem of Revival), SID_大地の天冠 (Diadem of the Earth), after his own
SID_預言者の天冠. Playable record only. Backup Person.before_soleldiadem.bin. Idempotent."""
import sys, os, shutil
for p in ('/home/claude/p1rec', '/home/claude/gd', '/home/claude', '/home/claude/work72'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'
if not os.path.exists('Person.before_soleldiadem.bin'): shutil.copy(G, 'Person.before_soleldiadem.bin')
P = SK(G); k = 'PID_ソレル'; f = P.get(k, 13)
for s in ('SID_大地の天冠', 'SID_再生の天冠'):
    if s not in f: f.insert(f.index('SID_預言者の天冠') + 1, s)
P.strs(k, 13, f); P.save(G); print(SK(G).get(k, 13))
