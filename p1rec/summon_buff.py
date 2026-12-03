"""Owner: buff Sandstorm Battalion (3 small Titanis), Hulking Help (1 large Titanis) and Drowned Legion (3 mummies);
Abyssal Vigor gets a darker cast.
Same method as Leda's beast: personal bases / growths on the summon-only Person rows (were all 0; the Jobs are shared
with enemies and stay untouched) and a summon-only copy of each weapon (the originals are carried by map enemies in
SC00_13 / SC00_15 / SC13_07, so they stay as they are)."""
import sys
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
P = SK(G + 'Person.bin'); I = SK(G + 'Item.bin')
IF = {}
for j, f in enumerate(I.F): IF.setdefault(f[0], j)
#        person                               base HP St Mg Dx Sp Lk Df Rs Ch      growth                                   weapon copy, (Mt, Hit, Crit)
T = [('PID_FW_召喚_マミー',               [12, 6, 0, 4, 3, 2, 6, 4, 0], [40, 30, 0, 20, 20, 10, 30, 25, 0], 'IID_マミー_物攻_青銅', 'IID_FW_召喚_マミー_物攻', (12, 90, 10)),
     ('PID_アナトリア召喚_タイタニス小型', [10, 6, 0, 5, 5, 2, 5, 4, 0], [35, 30, 0, 25, 30, 10, 25, 20, 0], 'IID_タイタニス小_物攻_銀', 'IID_FW_召喚_タイタニス小_物攻', (15, 100, 10)),
     ('PID_アナトリア召喚_タイタニス大型', [30, 15, 0, 10, 6, 6, 18, 10, 0], [60, 50, 0, 35, 20, 20, 50, 35, 0], 'IID_タイタニス大_物攻_銀', 'IID_FW_召喚_タイタニス大_物攻', (24, 95, 15))]
for pid, base, grow, src, new, (mt, hit, crit) in T:
    assert [P.get(pid, j) for j in range(41, 50)] == [0] * 9 and P.get(pid, 11) == [src]
    if new not in I.rows: I.clone(src, new)
    I.num(new, IF['威力'], mt); I.num(new, IF['命中'], hit); I.num(new, IF['必殺'], crit)
    for k, v in enumerate(base): P.num(pid, 41 + k, v)
    for k, v in enumerate(grow): P.num(pid, 87 + k, v)
    P.strs(pid, 11, [new])
# Abyssal Vigor: Berserk staff cast -> Thanatos staff cast (CombatMagic entry Rod_Thanatos, effect Magic_Thanatos_Wait)
assert I.get('IID_FW_冥力', IF['アセットフラグ']) == 'AID_バサーク'
I.sptr('IID_FW_冥力', IF['アセットフラグ'], 'AID_タナトス')
I.save(G + 'Item.bin'); P.save(G + 'Person.bin'); P = SK(G + 'Person.bin'); I = SK(G + 'Item.bin')
for pid, base, grow, src, new, _ in T:
    print(pid, P.get(pid, 11), [P.get(pid, j) for j in range(41, 50)], [P.get(pid, j) for j in range(87, 96)])
    print('  ', new, {f: I.get(new, IF[f]) for f in ('名前', '威力', '命中', '必殺', '重さ', '外射程', 'アセットフラグ')}, '| original', {f: I.get(src, IF[f]) for f in ('威力', '命中', '必殺')})
print(I.get('IID_FW_冥力', IF['アセットフラグ']), I.get('IID_タナトス', IF['アセットフラグ']) if 'IID_タナトス' in I.rows else '')
