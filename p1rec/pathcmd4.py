"""Owner 2026-12-13 (class commands, "Keep building don't ask me questions"): data rows of four new commands.
  Rogue, Ranger, Shadow Seeker, Trickster - "Backstab (enter invisibility - no enemies will target them; the next attack they deal is
      guaranteed to crit and to slow, if hit; steals enemy's equipped weapon if enemy falls from backstab. invisibility should have
      proper disappearing and reappearing visual and sound effects)"
  Wing Soldier, Celestial Trooper - "Soar (unit flies higher in the sky, cannot be targeted by enemies until unit's next turn. During
      soar, unit cannot counterattack ...)"; "soar only last for 1 turn like Riposte"
  Armored Ornius Rider, Bardinger, Orichaldia, The Cavalier - "Rev up (readies the unit's mount for a charge - in the unit's next round,
      spd *1.25 and mov+1, for the next attack, atk up by distance travelled ...)"
  Dragoon, Bau Lord - "bau cry (enemies in a cone shape in front of unit get confused, strength%; map animation only, make the bau cry
      sound and effect)"
  "Backstab, rev up and dual wield all take effect the next turn of the unit enabling it, and can not be used again until the unit has
  attacked with the buff effect".
Rows (Skill.bin), commands are clones of SID_FW_リポストの構え (self) or SID_FW_鬨の声 (foe area):
  SID_FW_隠密 (Backstab)  -> status SID_[e]FW_隠密[効果]: map-long (周期 01 寿命 0, as the duel markers), 必殺 +200, 同時習得 Aim's
                             SID_[e]FW_狙い[鈍足付与] (hit -> foe Spd x0.5 until the next player phase). 無効スキル = the status (no reuse
                             while held). Not targetable and removed when the unit attacks: code, duel_code.py (INV, ATK).
  SID_FW_天翔 (Soar)      -> status SID_[e]FW_天翔[効果]: 周期 03 寿命 1 (Riposte's: ends at the unit's next phase start), 同時習得
                             SID_攻撃禁止効果 (the game's no-counter flag of Confusion). Not targetable: code.
  SID_FW_疾走 (Rev Up)    -> status SID_[e]FW_疾走[効果]: map-long, 速さ x1.25, 移動 +1; 無効スキル = the status; removed when the
                             unit attacks (code). SID_[e]FW_疾走[突撃]: hidden, 物攻 / 魔攻 +1 per stack, 重複数 30, set to the spaces
                             moved by duel_code.py's RVS before the attack.
  SID_FW_竜哮 (Bau Cry)   -> clone of War Cry with the direction pick and cone of the game's SID_冥炎波 (選択方法 3, RID_放射３), no
                             status of its own; 同時習得 SID_必中攻撃 and SID_[e]FW_竜哮[混乱付与] (clone of SID_[e]瘴怪電波[混乱付与]: grants
                             the game's SID_混乱効果 = Confusion, can't counter) with the game's "Trigger % = Str" condition (1016 < 1001,
                             as SID_力の大防御).
My choice: the statuses start when the command is used (not at the unit's next phase); Rev Up's Spd x1.25 therefore also counts if the
unit is attacked before its next turn. Effects / sounds are the game's own (names below); none heard by me.
Job.bin 戦技スキル (mounted rows only for Soar / Rev Up / Bau Cry). Text: Skill.msbt / System_Bmap.msbt, USen and CNzh.
Backup bak_pathcmd4/. In place, idempotent. ORDER: after cmd_classes_1213.py; then the code scripts in their order (repair_hammer_code.py GEST, duel_code.py)."""
import sys, struct
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
BS, BSE = 'SID_FW_隠密', 'SID_[e]FW_隠密[効果]'
SO, SOE = 'SID_FW_天翔', 'SID_[e]FW_天翔[効果]'
RV, RVE, RVA = 'SID_FW_疾走', 'SID_[e]FW_疾走[効果]', 'SID_[e]FW_疾走[突撃]'
BC, BCR = 'SID_FW_竜哮', 'SID_[e]FW_竜哮[混乱付与]'
JOBS = {BS: ['JID_ローグ', 'JID_レンジャー', 'JID_シャドーシーカー', 'JID_トリックスター'],
        SO: ['JID_天翼兵', 'JID_聖天翼兵'],
        RV: ['JID_騎甲駝兵', 'JID_バーディンガー', 'JID_オリハルディア', 'JID_ザ・キャバリアー'],
        BC: ['JID_ドラグーン', 'JID_ドラゴンマスター']}
CMDS = {BS: 'MID_BtlMenu_Skill_Backstab', SO: 'MID_BtlMenu_Skill_Soar', RV: 'MID_BtlMenu_Skill_RevUp', BC: 'MID_BtlMenu_Skill_BauCry'}
T = {'MSID_FW_Backstab': ('MSID_Guard', 'Backstab', '背刺'),
     'MSID_H_FW_Backstab': ('MSID_H_Guard', "Unit vanishes: foes can't target it. Its next attack\nis a guaranteed crit and halves foe's Spd on hit.",
                            '隐身：敌人无法以本单位为目标。\n下次攻击必定必杀，命中时使敌人速度减半。'),
     'MSID_H_R_FW_Backstab': ('MSID_H_R_Def_Avo', "Can't be targeted by foes. Next attack is a guaranteed\ncrit and halves foe's Spd on hit.",
                              '敌人无法以本单位为目标。下次攻击\n必定必杀，命中时使敌人速度减半。'),
     'MSID_FW_Soar': ('MSID_Guard', 'Soar', '翱翔'),
     'MSID_H_FW_Soar': ('MSID_H_Guard', "Unit flies high: foes can't target it until unit's\nnext phase. Unit can't counterattack meanwhile.",
                        '飞向高空：敌人无法以本单位为目标。\n期间无法反击。\n（持续到自己的下一个行动阶段）'),
     'MSID_H_R_FW_Soar': ('MSID_H_R_Def_Avo', "Flying high: can't be targeted. Can't counterattack.", '高飞中：无法成为目标，无法反击。'),
     'MSID_FW_RevUp': ('MSID_Guard', 'Rev Up', '蓄势'),
     'MSID_H_FW_RevUp': ('MSID_H_Guard', "Readies the mount for a charge: Spd x1.25 and Mov+1\nuntil unit attacks. That attack gets Atk+1 for each\nspace moved in that turn.",
                         '整备坐骑准备冲锋：速度1.25倍，\n移动+1，持续到本单位攻击为止。\n该次攻击时，本回合每移动1格攻击+1。'),
     'MSID_H_R_FW_RevUp': ('MSID_H_R_Def_Avo', "Spd x1.25, Mov+1. Next attack: Atk+1 for each space\nmoved in that turn.",
                           '速度1.25倍，移动+1。下次攻击时，\n本回合每移动1格攻击+1。'),
     'MSID_FW_BauCry': ('MSID_Guard', 'Bau Cry', '巴乌咆哮'),
     'MSID_H_FW_BauCry': ('MSID_H_Guard', "Inflicts Confusion (can't counter) on foes in a cone\nin front of unit. Trigger % = Str.",
                          '使前方扇形范围内的敌人陷入混乱\n（无法反击）。根据力量%几率发动。')}
MENU = {CMDS[BS]: ('MID_BtlMenu_Skill_Calmdown', 'Backstab', '背刺'), CMDS[SO]: ('MID_BtlMenu_Skill_Calmdown', 'Soar', '翱翔'),
        CMDS[RV]: ('MID_BtlMenu_Skill_Calmdown', 'Rev Up', '蓄势'), CMDS[BC]: ('MID_BtlMenu_Skill_Calmdown', 'Bau Cry', '巴乌咆哮')}
X = Build('pathcmd4'); S = X.S
assert [X.sf[j] for j in (5, 23, 24, 25, 31, 49, 52, 53, 63, 85, 90, 119, 120, 126, 127, 128, 129, 130, 141, 144, 147, 148, 151, 152, 154)] == \
    ['コマンド名', '引数１', '比較', '引数２', '無効スキル', '重複数', '周期', '寿命', '必殺', '移動', '速さ', '同時習得スキル', '付与効果スキル',
     '効果範囲', '表示範囲', '範囲近', '範囲遠', '配置確率', '発動エフェクト', '命中エフェクト', '戦闘モーション', 'BMAPモーション', '発動サウンド',
     '状態エフェクト', '表示アイコン']
def cyc(k, b):   # 周期 (u8[], schema entry size 1), one value
    if S.get(k, 52) == ['%02x' % b]: return
    a = S.o(k) + S.F[52][3]; arr = S.K.append(bytes([b]) + bytes(7))
    struct.pack_into('<HH', S.K.data, a, 1, 1); S.K.set_ptr(a + 8, ('d', arr))
def self_cmd(A, E, name, cmd, eff, snd):
    X.clone('SID_FW_リポストの構え', A); X.clone('SID_[e]FW_集中[効果]', E)
    X.st(A, 0, 'MSID_FW_' + name); X.st(A, 2, 'MSID_H_FW_' + name); X.st(A, 5, cmd); X.ls(A, 120, [E])
    X.st(A, 147, '補助'); X.st(A, 141, eff); X.st(A, 144, 'MartialArts_StatusUP_00'); X.st(A, 151, snd)
    X.st(E, 0, 'MSID_FW_' + name); X.st(E, 2, 'MSID_H_R_FW_' + name); X.ls(E, 3, []); X.zero_stats(E); X.nm(E, 49, 1)
    X.st(E, 152, None); X.st(E, 154, 'IconCombatArts_Special'); X.nm(E, 130, 0); X.nm(E, 37, 4095)
    assert S.get(E, 19) == 2 and S.get(A, 9) == 1 and S.get(A, 10) == 3
# ---- Backstab
self_cmd(BS, BSE, 'Backstab', CMDS[BS], 'Bmap_BrazeArts_ShadowVanish_Done', 'SE_EFF_BlazeArts_ShadowVanish_Shoot')
X.st(BS, 148, 'BmapArtsS')
cyc(BSE, 1); X.nm(BSE, 53, 0); X.nm(BSE, 63, 200); X.ls(BSE, 119, ['SID_[e]FW_狙い[鈍足付与]'])
if S.get(BS, 31) != [[BSE]]: S.nested(BS, 31, [[BSE]])
# ---- Soar (周期 03 寿命 1 = Riposte's status)
self_cmd(SO, SOE, 'Soar', CMDS[SO], 'Onslaught_Bmap_Bird_MagicWind', 'SE_ACT_Voice_Pegasus_Roar')
X.st(SO, 148, 'Charge'); cyc(SOE, 3); X.nm(SOE, 53, 1); X.ls(SOE, 119, ['SID_攻撃禁止効果'])
if S.get(SO, 31) != [[SOE]]: S.nested(SO, 31, [[SOE]])
# ---- Rev Up
self_cmd(RV, RVE, 'RevUp', CMDS[RV], 'Onslaught_Bmap_Elephant_Smoke', 'SE_ACT_Voice_Horse_Charge')
X.st(RV, 148, 'Charge'); cyc(RVE, 1); X.nm(RVE, 53, 0); X.nm(RVE, 90, 1.25); X.nm(RVE, 85, 1)
X.st(RVE, 152, 'Bmap_BrazeArts_BelAuraA_Speed_Loop')
if S.get(RV, 31) != [[RVE]]: S.nested(RV, 31, [[RVE]])
# the charge bonus: hidden, 物攻 / 魔攻 +1 per stack (flat combat stats are multiplied by the stack count, stack_pct_code.py), 重複数 30;
# duel_code.py's RVS sets it to the spaces moved before a real battle, ATK removes it after the attack
X.clone(RVE, RVA); X.zero_stats(RVA); X.nm(RVA, 57, 1); X.nm(RVA, 58, 1); X.nm(RVA, 49, 30); X.nm(RVA, 140, 4); X.st(RVA, 152, None); cyc(RVA, 1); X.nm(RVA, 53, 0)
# ---- Bau Cry: War Cry's foe-area command with SID_冥炎波's direction pick and cone
X.clone('SID_FW_鬨の声', BC); X.clone('SID_[e]瘴怪電波[混乱付与]', BCR)
X.st(BC, 0, 'MSID_FW_BauCry'); X.st(BC, 2, 'MSID_H_FW_BauCry'); X.st(BC, 5, CMDS[BC])
if S.get(BC, 31): S.nested(BC, 31, [])
X.ls(BC, 120, []); X.ls(BC, 119, ['SID_必中攻撃', BCR])
X.nm(BC, 9, 3); X.st(BC, 126, 'RID_放射３'); X.st(BC, 127, 'RID_放射３'); X.nm(BC, 128, 0); X.nm(BC, 129, 0)
X.st(BC, 141, 'Bmap_Stratagem_Trigger_Assault'); X.st(BC, 144, 'Stratagem_ForwardConfusion_Bmap_Hit'); X.st(BC, 151, 'SE_ACT_Voice_DragonS_Roar')
X.nm(BCR, 23, 1016); X.nm(BCR, 24, 5); X.nm(BCR, 25, 1001)
assert S.get(BCR, 120) == ['SID_混乱効果'] and S.get(BCR, 22) == 3
assert S.get(SOE, 52) == ['03'] and S.get(BSE, 52) == ['01'] and S.get(RVE, 52) == ['01']
X.save()
for A, jobs in JOBS.items(): X.jobs(A, jobs)
X.text(T, MENU)
X.check(BS, [j for l in JOBS.values() for j in l])
N = SK(G + 'Skill.bin')
for k in (BS, BSE, SO, SOE, RV, RVE, RVA, BC, BCR):
    print(k, {N.F[j][0] + (str(j) if 57 <= j <= 96 else ''): N.get(k, j) for j in range(len(N.F)) if N.get(k, j) not in (0, None, [], '', False, F1) and j not in (22, 26, 45)})
