"""Owner 2026-12-12 (path commands, black magic): "Black magic - channel - next magic attack will be based on mag *2, but
also costs 5 times as many uses (need magic channeling animation and proper self buff effect and sound effect)".
Classes approved on the card "Approve these defaults for Aim, Channel and Pray while you sleep?" (2026-12-12): Shaman, Vates,
Druid, and the Avatar.
DIFFERENT from that card's "all last until the user's next phase": 周期 03 ends at the START of the user's next phase, so the
user could never attack with it on their own turn. Built as 周期 06 寿命 1 = "through unit's next combat" (the game's own
after-combat buffs, e.g. SID_[e]魔力増幅[効果]), which is the owner's "next magic attack". Reported to the owner.
Rows (Skill.bin):
  SID_FW_集中           command, clone of SID_FW_リポストの構え; 付与効果スキル = the status. Map gesture (BMAPモーション) 'Charge';
                        close-up 戦闘モーション 補助 ('Rod', as Pray). It was 'Charge' (through repair_hammer_code.py's HKA / HKB
                        list), but on a Sage in Eden (2026-12-12) that left the unit standing ~5 s with no gesture before the aura.
  SID_[e]FW_集中[効果]  status, clone of SID_[e]魔力増幅[効果] (timing 2, 周期 06 寿命 1): 魔力 x1.5 (field 88; x2.0 until balance_pass.py, 2026-12-29; precedent
                        SID_[e]熱狂の歌_３部[効果] 魔力 x1.5 on a timing 2 status), 重複数 1, 状態エフェクト
                        Bmap_Charge_Onslaught_Loop (the game's charge aura loop while the status is held).
The 5x uses are code: channel_uses_code.py multiplies the uses a fight takes from the weapon while the battle side holds
the status (every weapon kind, not only magic). Text: Skill.msbt / System_Bmap.msbt, USen and CNzh. Job.bin 戦技スキル of the four classes.
Backup bak_channel/. In place, idempotent. ORDER: before repair_hammer_code.py and channel_uses_code.py."""
import sys
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
A, E = 'SID_FW_集中', 'SID_[e]FW_集中[効果]'
JOBS = ['JID_シャーマン', 'JID_ウァテス', 'JID_ドルイド', 'JID_ジ・アヴァタール']
CMD = 'MID_BtlMenu_Skill_Channel'
T = {'MSID_FW_Channel': ('MSID_Guard', 'Channel', '凝神'),
     'MSID_H_FW_Channel': ('MSID_H_Guard', "Multiplies Mag by 1.5 for unit's next magic\nattack, but it costs 5 times as many uses.",
                           '下次魔法攻击时魔力变为1.5倍，\n但使用次数的消耗变为5倍。'),
     'MSID_H_R_FW_Channel': ('MSID_H_R_Def_Avo', "Multiplies Mag by 1.5 through unit's next\ncombat. Magic costs 5 times as many uses.",
                             '魔力变为1.5倍，魔法的使用次数\n消耗变为5倍。（战斗1次后复原）')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Channel', '凝神')}
X = Build('channel'); S = X.S
assert (X.sf[5], X.sf[49], X.sf[88], X.sf[120], X.sf[130], X.sf[141], X.sf[144], X.sf[151], X.sf[152]) == \
    ('コマンド名', '重複数', '魔力', '付与効果スキル', '配置確率', '発動エフェクト', '命中エフェクト', '発動サウンド', '状態エフェクト')
X.clone('SID_FW_リポストの構え', A); X.clone('SID_[e]魔力増幅[効果]', E)
X.st(A, 0, 'MSID_FW_Channel'); X.st(A, 2, 'MSID_H_FW_Channel'); X.st(A, 5, CMD); X.ls(A, 120, [E]); X.motion(A, 'Charge'); X.st(A, 147, '補助'); X.st(A, 148, 'BmapArtsM')   # 2026-12-13: map gesture BmapArtsM (magic arts cast pose, owner asked for a better stance); 2026-12-12: close-up 'Charge' made a Sage wait ~5 s with no gesture (Eden); 補助 ('Rod', as Pray) is instant
X.st(A, 141, 'Bmap_StatusUp'); X.st(A, 144, 'MartialArts_StatusUP_00')
X.st(A, 151, 'SE_ACT_Gambit_ZOC_Appear')   # the sound the game's own 発動サウンド rows use most (26 rows); not heard by me
X.st(E, 0, 'MSID_FW_Channel'); X.st(E, 2, 'MSID_H_R_FW_Channel'); X.ls(E, 3, []); X.zero_stats(E); X.nm(E, 88, 1.5); X.nm(E, 49, 1)
X.st(E, 152, 'Bmap_Charge_Onslaught_Loop'); X.st(E, 154, 'IconCombatArts_Special'); X.nm(E, 130, 0)
assert S.get(E, 52) == ['06'] and S.get(E, 53) == 1 and S.get(E, 19) == 2
X.nm(E, 37, 4095)   # 有効行動: all bits; see aim.py (2959 / 2623 did nothing on a unit holding a bow, Eden 2026-12-12)
X.save(); X.jobs(A, JOBS); X.text(T, MENU); X.check(A, JOBS)
N = SK(G + 'Skill.bin')
for k in (A, E):
    print(k, {N.F[j][0] + (str(j) if 57 <= j <= 96 else ''): N.get(k, j) for j in range(len(N.F)) if N.get(k, j) not in (0, None, [], '', False, F1) and j not in (22, 26, 45)})
