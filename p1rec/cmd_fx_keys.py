"""Rev Up / Dual Wield: real effect keys and the command shout (owner 2026-12-14: "rev up and dual wield do not have voiceline or
vfx when triggered (they do have an effect after triggering indicating they are charged up)").
Read (update romfs Effect/Data/data_effect.elf, read only; main.mem):
  - An effect name in Skill 141 / 144 is looked up by a binary search on the KEY (+0 of each 0x150-byte eft::data::s_data entry,
    0xBDC9A0 -> 0x1A42090 strcmp). The entry's +8 is the emitter set it plays, which is not always the key: the BelAura entries
    are keyed "..._Done" and play "..._Start". A name that is no key finds nothing, so nothing draws.
  - SID_FW_双持 141 and 144 and SID_FW_疾走 144 held 'Bmap_BrazeArts_BelAuraA_MagicResistance_Burst_Start' /
    '..._Speed_Burst_Start': emitter set names, no keys. The game's own 理ノ覚醒（バースト） / 閃ノ覚醒（バースト） use the keys
    'Bmap_BrazeArts_BelAuraA_MagicResistance_Burst_Done' / 'Bmap_BrazeArts_BelAuraA_Speed_Burst_Done' in 141.
  - The pack of an entry is the set bit of its 762-bit mask at +0x78 (0x9B3810): MagicResistance -> ArtsBmapBelMagicDefense,
    Speed -> ArtsBmapBelSpeed (index into eft::data::s_category). 0xBDD1A0 asks for that pack (0xBE3220) when the effect starts.
  - Voice: 演出ボイス (150) is played on the map only by the gesture '計略' (its Signal_Voice, War Cry / Duel); repair_hammer_code.py's
    HV now plays a 'Strategy' 演出ボイス through the game's map voice call 0x820BC0 for any other gesture.
Changes: SID_FW_双持 141 and 144 -> 'MartialArts_StatusUP_00' (gold combat-art power-up burst), SID_FW_疾走 144 -> 'Bmap_StatusUp'
         (the game's stat-up glow); both replaced the purple BelAura '..._Burst_Done' keys on the owner's request of 2026-12-15
         (141 Onslaught_Bmap_Elephant_Smoke on Rev Up is a key and stays); 150 演出ボイス 'Strategy' on both (as War Cry, Duel, Bau Cry).
Not changed: BMAPモーション (Dual Wield BmapArtsM, Rev Up Bark = the rear-up of revup_bark.py), 発動サウンド.
Backup bak_cmdfxkeys/. In place, idempotent. ORDER: after pathcmd5.py, cmd_fx2_1213.py, revup_bark.py (they set these fields)."""
# 2026-12-15 evening (owner: "I do not like the map trigger effects you selected for dual wield and rev up, they are too purple and
#  ominous. use a different one that is more fitting", "for each"): Dual Wield -> the gold combat-art power-up burst
#  (MartialArts_StatusUP_00, pack MartialArtsAtkStatusUP; drew in 144 on this map for Riposte on 12-13). Tried first in Eden
#  2026-12-15, both drew nothing on Kai: Stratagem_Magic_Thunder_MagicCircleA (battle-scene key) and Bmap_Stratagem_Trigger_
#  MagicThunder (pack StratagemBmapMagicFire, likely not loaded on a map without stratagems; not traced). Rev Up -> the game's stat-up effect (Bmap_StatusUp, pack
#  UIBmapCMN). Both are keys of eft::data::s_data.
import sys
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
X = Build('cmdfxkeys'); S = X.S
assert (X.sf[141], X.sf[144], X.sf[150]) == ('発動エフェクト', '命中エフェクト', '演出ボイス')
CH = {('SID_FW_双持', 141): 'MartialArts_StatusUP_00', ('SID_FW_双持', 144): 'MartialArts_StatusUP_00',
      ('SID_FW_疾走', 144): 'Bmap_StatusUp',
      ('SID_FW_双持', 150): 'Strategy', ('SID_FW_疾走', 150): 'Strategy'}
for (k, j), v in CH.items():
    X.st(k, j, v)
X.save()
B, N = SK(X.BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
cells = [(k, j) for k in N.rows for j in range(len(N.F)) if k not in B.rows or N.get(k, j) != B.get(k, j)]
assert set(cells) <= set(CH), cells
for (k, j), v in CH.items(): assert N.get(k, j) == v, (k, j, N.get(k, j))
for c in cells: print(c, B.get(*c), '->', N.get(*c))
