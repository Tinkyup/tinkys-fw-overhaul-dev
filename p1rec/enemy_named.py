"""Owner 2026-12-08: "make them 80% and make enemies with class 90% (named captains generals and bosses still 100%)". Marks the enemies that
army_match_code.py matches at 100%: Person.bin field 96 (視界 own growth, +0x22E, never read by the game; enemy_switch_code.py no longer subtracts it) = 1.
List named_enemies.json (made once from the shipped tables, then frozen): persons without the roster flag on an enemy side (Dispos 軍 1 / 2, EN / DN / GM / BD / WD rows)
that have SID_将星, SID_大将星 or SID_撃破対象 in 強制スキル, or a name of their own (English name not used by rank-and-file enemies). Soldiers standing in for a
character without such a skill are not on it, nor is the Underworld Pillar. Run after enemy_growth_restore.py (it clears the field). Idempotent."""
import sys, json
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
F = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'; L = set(json.load(open('/home/claude/p1rec/named_enemies.json')))
SUM = {'PID_FW_召喚_マミー': 80, 'PID_アナトリア召喚_タイタニス小型': 80, 'PID_アナトリア召喚_タイタニス大型': 100, 'PID_レダ召喚_魔獣': 100}   # % of the summoner (summon_match_code.py)
P = SK(F); assert P.F[96][0] == '視界' and P.F[96][3] == 0x22e and L <= set(P.rows)
for k in P.rows:
    if not k: continue
    assert k not in L or not (P.get(k, 3) or 0) & 1
    v = 2 if k == 'PID_ミュソン' else SUM.get(k, int(k in L))   # 2 = Last Word (cond_stats_code.py)
    if P.get(k, 96) != v: P.num(k, 96, v)
P.save(F); P = SK(F); assert {k for k in P.rows if k and P.get(k, 96) == 1} == L; print('named enemies', len(L))
