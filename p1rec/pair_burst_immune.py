"""Eishet / Yanjin hidden pair skills also make them immune to Burst: the two hidden skills grant, through
同時習得スキル (granted while the skill is held, like SID_冥府値 -> SID_掌握バースト), the game's own markers
SID_汚染無効 (Blaze gauge never rises: carried by Jura, Mars, Smyrnos, Credna, Kalla, Aurora) and SID_バースト無効
(cannot Burst: carried by Orchel and Anatolia)."""
import sys
sys.path.insert(0, '/home/claude/work72')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
S = SK(G + 'Skill.bin'); F = [f[0].split('\n')[0] for f in S.F]; i = F.index('同時習得スキル'); assert i == 119
ADD = ['SID_汚染無効', 'SID_バースト無効']
for a in ADD: assert a in S.rows
for k in ('SID_[e]FW_Eishet_with_Yanjin', 'SID_[e]FW_Yanjin_with_Eishet'):
    cur = S.get(k, i) or []; S.strs(k, i, cur + [a for a in ADD if a not in cur])
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
for k in ('SID_[e]FW_Eishet_with_Yanjin', 'SID_[e]FW_Yanjin_with_Eishet', 'SID_冥府値'): print(k, S.get(k, i), S.get(k, 30), S.get(k, 140))
print(len(S.rows))
