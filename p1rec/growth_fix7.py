"""Seven added units had growths = the game's values x1.2 + 10 instead of the pack's rule (game's own +10): Eishet,
Yanjin, Gilchris, Lechner, Shenlo, Baozi, Dyan (totals 498-534 instead of 430-460). Set to the game's value +10."""
import sys
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
PATH = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'
P = SK(PATH); V = SK('/home/claude/gd/x/GameData/Person.bin')
for n in ('イシエト', 'ガンシン', 'ギルキルス', 'レヒネル', 'シンラ', 'ヒョウシ', 'ダヤン'):
    pid = 'PID_' + n; old = [P.get(pid, j) for j in range(87, 96)]; new = [V.get(pid, j) + 10 for j in range(87, 96)]
    assert all(round(v * 1.2) + 10 == o for v, o in zip([V.get(pid, j) for j in range(87, 96)], old)), (n, old)
    for j, v in zip(range(87, 96), new): P.num(pid, j, v)
    print(n, old, sum(old), '->', new, sum(new))
P.save(PATH)
