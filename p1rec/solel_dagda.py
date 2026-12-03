"""Owner 2026-12-02: Solel gets Dagda's two dragon-form latent abilities and a personal 'survive a lethal hit at HP >= 2'.
PID_ソレル forced skills += SID_神威の肉体 (Divine Protection, the game's unused personal: if HP >= 2 and damage would
reduce it to 0, leaves 1 HP), SID_魂の漲り (Overflowing Soul: HP at the start of his phase) and SID_神力の覚醒 (Divine
Awakening: Str/Mag/Dex/Spd/Lck/Def/Res +5), the two latent skills of Dagda's dragon (Person.bin 難易度差分 DID_SC30_06_ダグザ竜).
Playable record only (forced list, so the paralogue copy sharing LID_ソレル is not affected). Backup
Person.before_soleldagda.bin. Idempotent."""
import sys, os, shutil
for p in ('/home/claude/p1rec', '/home/claude/gd', '/home/claude', '/home/claude/work72'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'
if not os.path.exists('Person.before_soleldagda.bin'): shutil.copy(G, 'Person.before_soleldagda.bin')
P = SK(G); k = 'PID_ソレル'; f = P.get(k, 13)
at = f.index('SID_預言者の天冠') + 1
for s in ('SID_神力の覚醒', 'SID_魂の漲り', 'SID_神威の肉体'):
    if s not in f: f.insert(at, s)
P.strs(k, 13, f); P.save(G); print(SK(G).get(k, 13))
