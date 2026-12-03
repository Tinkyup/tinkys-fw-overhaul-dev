"""Added recruits join in the starting class of the game's own default list for the character (first class after
'no class' in vanilla 前期デフォルト兵種), at level 1 (固定成長 1, as every recruit already has). Owner's choice 2026-11-29.
Eishet's list holds only The Eternal, so she stays; Orpheus has no list - lowest class of the Wiseman line (Diviner).
Class abilities stay tied to the classes chosen earlier and switch on when the unit reaches them. Saves are not touched."""
import sys
sys.path.insert(0, '/home/claude/work72')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
P = SK(G + 'Person.bin'); V = SK('/home/claude/gd/x/GameData/Person.bin'); J = SK(G + 'Job.bin')
U = ['イシエト', 'ガンシン', 'ギルキルス', 'レヒネル', 'シンラ', 'チルネシュ', 'チェイエン', 'クレオブロス', 'ミュソン', 'ヒョウシ', 'ダヤン', 'オルフェウス']
for n in U:
    k = 'PID_' + n; vl = [x for x in (V.get(k, 8) or []) if x not in ('JID_無職', 'JID_無し')]
    job = vl[0] if vl else 'JID_呪い師'
    assert job in J.rows
    old = P.get(k, 7); P.sptr(k, 7, job); P.num(k, 33, 1); P.num(k, 34, 0)
    print(n, old, '->', job, 'rank', J.get(job, 3))
P.save(G + 'Person.bin')
