"""Owner 2026-12-14 (Awakened command): "queue command for Awakened - Energize - transfer unit's own equipped magic use to an
ajacent unit's equipped magic use by 5 (up to the magic's cap). the two equipped magic don't need to be the same ones. Not
selectable on units that do not have a magic equipped. should have proper animations (can use the push animation with energy
flow like vfx and sfx)"; "can you start it now?".
Rows (Skill.bin):
  SID_FW_充填            command, clone of SID_FW_修理 (Repair: adjacent-ally command, 選択方法 1, 選択対象 2, 効果対象 2, range 1).
                         Changes from Repair: no mount / flying rule (無効スキル 31 = []); 配置確率 0 (Repair's 0xF5 is the
                         staff gesture trigger of repair_gesture_code.py); target-side 必要スキル (33) = [[SID_黒魔法],
                         [SID_白魔法]] (the game's equip-type skills, outer list = OR): the picked ally needs a black or white
                         magic equipped (Eden 12-14: Lillian with a bow could not be picked). 強制装備 stays IID_無し: with
                         none, the menu entry opened the Combat Arts list (Eden 12-14, twice). With IID_無し the user's
                         magic is put away during the action, so a user-side 必要スキル (30) on magic stopped the effect
                         (nothing reached HKE; as aim.py found for the bow): 30 = []. A user with no magic equipped spends
                         the action and nothing moves (HKE's magic lookup returns 0; not tested in game).
                         Gesture: 戦闘モーション None, BMAPモーション 位置替え (モーション sheet -> 'Attack1', the push of
                         the game's Swap / Shove); repair_hammer_code.py's GEST / GH list it too.
                         命中エフェクト Bmap_Skill_Heal_SharedHealing00_Hit and 発動エフェクト ..._SharedHealing01_Hit (the game's
                         Shared Healing light, SID_共なる治癒 / ＋), 発動サウンド SE_ACT_LD_Summon_BrazeArts_Song_E_Trigger.
  SID_[e]FW_充填[効果]   hidden marker given to the ally, clone of SID_[e]FW_修理[効果] (no stats, 周期 09 寿命 1), 配置確率 0xF7 =
                         trigger of warcry_taunt_code.py's HKE (moves the uses; see that script).
Job.bin 戦技スキル: JID_覚者 (Awakened). Text: Skill.msbt and System_Bmap.msbt, USen and CNzh (package.sh copies USen to EUen).
Backup bak_energize/. In place, idempotent. ORDER: before warcry_taunt_code.py and repair_hammer_code.py (both read these rows)."""
import sys
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
A, M = 'SID_FW_充填', 'SID_[e]FW_充填[効果]'
JOBS = ['JID_覚者']
CMD = 'MID_BtlMenu_Skill_Energize'
NEED = [['SID_黒魔法'], ['SID_白魔法']]
T = {'MSID_FW_Energize': ('MSID_Guard', 'Energize', '充能'),
     'MSID_H_FW_Energize': ('MSID_H_Guard', "Gives up to 5 uses of the equipped magic to the\nequipped magic of an adjacent ally (up to its max).\nBoth units need magic equipped.",
                            '将装备魔法的使用次数最多5次\n转给相邻我方装备的魔法。\n（双方均需装备魔法）'),
     'MSID_H_R_FW_Energize': ('MSID_H_R_Def_Avo', 'Magic uses received.', '魔法使用次数已补充。')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Energize', '充能')}
X = Build('energize'); S = X.S
assert (X.sf[30], X.sf[31], X.sf[33], X.sf[120], X.sf[130], X.sf[141], X.sf[144], X.sf[151]) == \
    ('必要スキル', '無効スキル', '必要スキル', '付与効果スキル', '配置確率', '発動エフェクト', '命中エフェクト', '発動サウンド')
for k in ('SID_黒魔法', 'SID_白魔法'): assert S.get(k, 14) == 1 and S.get(k, 119) == ['SID_魔法[全]'], k
assert all(S.get(k, 130) != 0xF7 for k in S.rows if k not in (A, M))
X.clone('SID_FW_修理', A); X.clone('SID_[e]FW_修理[効果]', M)
X.st(A, 0, 'MSID_FW_Energize'); X.st(A, 2, 'MSID_H_FW_Energize'); X.st(A, 5, CMD)
X.nest(A, 30, []); X.nest(A, 33, NEED)
# User side: no 必要スキル. With 強制装備 IID_無し the user's magic is put away for the action, and a user-side magic
# requirement then fails when 付与効果 is applied: nothing reached warcry_taunt_code.py's HKE (Eden 2026-12-14, log build),
# the same finding as aim.py. A user with no magic equipped gets nothing from HKE (its magic lookup returns 0).
X.nest(A, 31, [])   # Repair's no-mount / no-flying rule is not wanted here
X.st(A, 124, 'IID_無し')   # as Repair: with no 強制装備 the menu entry opens the Combat Arts list instead of the command (Eden 12-14, twice)
X.nm(A, 130, 0); X.ls(A, 120, [M]); X.st(A, 147, None); X.st(A, 148, '位置替え')   # map route (as Shield Ally): a 戦闘モーション sends it to the command scene, where the marker never reached 0x6CC220 (Eden log 12-14)
X.st(A, 141, 'Bmap_Skill_Heal_SharedHealing01_Hit'); X.st(A, 144, 'Bmap_Skill_Heal_SharedHealing00_Hit')
X.st(A, 151, 'SE_ACT_LD_Summon_BrazeArts_Song_E_Trigger')
assert (S.get(A, 9), S.get(A, 10), S.get(A, 40), S.get(A, 46), S.get(A, 47)) == (1, 2, 2, 1, 1)
X.st(M, 0, 'MSID_FW_Energize'); X.st(M, 2, 'MSID_H_R_FW_Energize'); X.nm(M, 130, 0xF7)
assert S.get(M, 140) == 4 and S.get(M, 52) == ['09'] and S.get(M, 53) == 1
X.save(); X.jobs(A, JOBS); X.text(T, MENU); X.check(A, JOBS)
N = SK(G + 'Skill.bin')
for k in (A, M):
    print(k, {N.F[j][0] + str(j): N.get(k, j) for j in range(len(N.F)) if N.get(k, j) not in (0, None, [], '', False, F1) and j not in (22, 26, 45)})
