"""Owner 2026-12-08: "can you make the arcs effective against undead". The 9 Arc weapons and their forged versions (38 rows) get
SID_冥魔有効 (effective, as Seraphim / Starlight) at the end of 装備スキル. Arc = the help text calls it an Arc (圣刻).
Not changed: the story-event copy IID_ソレルの輝槍_SCXX_08; shields, wand, accessories; relics and dark weapons (no Arcs).
No text: the game's physical weapons never name their effectiveness (フリッサ, spears). Backup bak_arcundead/Item.bin. Idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Item.bin'; BK = '/home/claude/p1rec/bak_arcundead/Item.bin'
os.makedirs(os.path.dirname(BK), exist_ok=True)
if not os.path.exists(BK): shutil.copy(P, BK)
E = 'SID_冥魔有効'
ARCS = ['IID_' + a + s for a in ('マーズの熱剣', 'アウロラの星槍', 'ソレルの輝槍', 'ダグザの棍棒', 'クレールの大槌', 'イデアの弓', 'カーラの聖弓', 'スミルノスの雷甲', '風火輪')
        for s in ('', '＋１', '＋２', '＋３') + (('＋４', '＋５') if a == 'ソレルの輝槍' else ())]
I = SK(P); assert len(ARCS) == 38 and I.F[52][0] == '装備スキル' and all(k in I.rows for k in ARCS)
todo = [k for k in ARCS if E not in I.get(k, 52)]
for k in todo: I.strs(k, 52, I.get(k, 52) + [E])
if todo: I.save(P)
A, B = SK(BK), SK(P); n = 0; assert list(A.rows) == list(B.rows)
for k in B.rows:
    if not k: continue
    for j in range(len(B.F)):
        if A.get(k, j) != B.get(k, j): assert k in ARCS and j == 52 and B.get(k, j) == A.get(k, j) + [E], (k, j); n += 1
print('rows changed now', len(todo), '| cells different from the backup', n)
