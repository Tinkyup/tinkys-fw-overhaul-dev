"""Owner 2026-12-12 (path commands, bow): "Bow - aim - hit +10, next attack will be one of below: 1. Effective against foe
(25%) 2.foe become immobilized (like Dietrich blaze art effect) (50%) 3.foe's speed is halved (25%). effect is removed if hit
by an attack (need self buff effect with sound, and bow aiming animation)".
Classes approved on the card "Approve these defaults for Aim, Channel and Pray while you sleep?" (2026-12-12): Archer, Sniper,
Master Arch, Calamity.
DIFFERENT from that card's "all last until the user's next phase" (see channel.py): the statuses are 周期 06 寿命 1 = through
the unit's next combat. Reported to the owner.
Rows (Skill.bin):
  SID_FW_狙い             command, clone of SID_FW_リポストの構え; 必要スキル SID_弓 (bow equipped, as the bow arts) and
                          強制装備 cleared (with IID_無し the bow is put away and the requirement fails: Eden, nothing was
                          applied), so the command opens the arts-style weapon pick ("瞄准 消耗耐久 0") before it runs.
                          付与効果スキル = [印], [効果]. Gesture 射弱 (モーション sheet key -> 'AttackS1', the bow's draw and shot)
                          through repair_hammer_code.py's HKA / HKB list.
  SID_[e]FW_狙い[印]      hidden marker, clone of SID_[e]FW_祈り[印]; 配置確率 0xFC = trigger of warcry_taunt_code.py's HKM: one
                          of the three riders below is granted to the same unit, 25 / 50 / 25 %. Granted before [効果].
  SID_[e]FW_狙い[効果]    status, clone of SID_[e]魔力増幅[効果] (timing 2, 周期 06 寿命 1): 命中 +10. 同時習得スキル = [解除].
  SID_[e]FW_狙い[特効]    rider 1, status 06: 同時習得スキル SID_FW_全有効 (pattern of SID_[e]滅冥の歌[効果] + SID_冥魔有効).
  SID_FW_全有効           clone of SID_騎兵有効 (timing 6, 効果 1 = effective) without the foe-type condition (field 33); the
                          foe-side 無効スキル keeps SID_有効無効 only.
  SID_[e]FW_狙い[足止]    rider 2, status 06: 同時習得スキル SID_移動不能攻撃, the game's own hidden "attack hits -> SID_移動不能"
                          row (timing 18, 行動 1, 1021 >= 1). SID_移動不能 is what Dietrich's SID_影縛 grants.
  SID_[e]FW_狙い[鈍足]    rider 3, status 06: 同時習得スキル [鈍足付与].
  SID_[e]FW_狙い[鈍足付与] clone of SID_移動不能攻撃 granting [速さ半減].
  SID_[e]FW_狙い[速さ半減] foe status, clone of SID_[e]FW_鬨の声[効果] (War Cry's debuff, 周期 09 寿命 1) without its marker:
                          速さ x0.5.
  SID_[e]FW_狙い[解除]    clone of SID_[e]冥府への手招き[演出] (timing 18, 行動 2, 1021 >= 1 = "unit is attacked and takes
                          damage", 効果対象 3) with 効果 31 (remove, as SID_[e]獣の衝動[解除]) and 付与効果スキル = the four
                          statuses: "effect is removed if hit by an attack".
All statuses and riders have 有効行動 4095: with the clone's 2959 the status did nothing on a unit holding a bow (Eden); which
bit matters was not read in the code.
Eden 2026-12-12 (test-only class file, mounted Bow Knight): Hit 234 -> 244, one rider per use, kept into the next turn when not
attacked, gone after the unit's own fight and after being attacked. With all three sub-skills on the riders (test build): forecast
damage 42 -> 60 on the same foe, and a hit foe went Spd 83 -> 41 and Move 6 -> 0.
Text: Skill.msbt / System_Bmap.msbt, USen and CNzh. Job.bin 戦技スキル of the four classes.
Backup bak_aim/. In place, idempotent. ORDER: before warcry_taunt_code.py and repair_hammer_code.py."""
import sys
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
A, E, R1, R2, R3 = 'SID_FW_狙い', 'SID_[e]FW_狙い[効果]', 'SID_[e]FW_狙い[特効]', 'SID_[e]FW_狙い[足止]', 'SID_[e]FW_狙い[鈍足]'
EFF, G3, D3, X0, M = 'SID_FW_全有効', 'SID_[e]FW_狙い[鈍足付与]', 'SID_[e]FW_狙い[速さ半減]', 'SID_[e]FW_狙い[解除]', 'SID_[e]FW_狙い[印]'
JOBS = ['JID_アーチャー', 'JID_スナイパー', 'JID_マスターアーチ', 'JID_ザ・カラミティ']
CMD = 'MID_BtlMenu_Skill_Aim'
T = {'MSID_FW_Aim': ('MSID_Guard', 'Aim', '瞄准'),
     'MSID_FW_AimEff': ('MSID_Guard', 'Aim: Effective', '瞄准・有效'), 'MSID_FW_AimStop': ('MSID_Guard', 'Aim: Immobilize', '瞄准・无法移动'),
     'MSID_FW_AimSlow': ('MSID_Guard', 'Aim: Slow', '瞄准・减速'), 'MSID_FW_AimSlowed': ('MSID_Guard', 'Slowed', '减速'),
     'MSID_H_FW_Aim': ('MSID_H_Guard', "Grants Hit+10 and one random effect to unit's next\nattack: effective (25%), Immobilize (50%) or halved\nSpd (25%). Lost if unit is hit.",
                       '下次攻击命中+10，并随机附加：\n有效（25%）／无法移动（50%）／\n速度减半（25%）。被击中则解除。'),
     'MSID_H_R_FW_Aim': ('MSID_H_R_Def_Avo', "Grants Hit+10 through unit's next combat.\nLost if unit is hit.", '命中+10。（战斗1次后复原）\n被击中则解除。'),
     'MSID_H_R_FW_AimEff': ('MSID_H_R_Def_Avo', "Unit's next attack is effective against foe.", '下次攻击对敌人有效。'),
     'MSID_H_R_FW_AimStop': ('MSID_H_R_Def_Avo', "If unit's next attack hits, inflicts Immobilize\non foe.", '下次攻击命中时，\n使敌人陷入无法移动状态。'),
     'MSID_H_R_FW_AimSlow': ('MSID_H_R_Def_Avo', "If unit's next attack hits, halves foe's Spd.", '下次攻击命中时，\n使敌人的速度减半。'),
     'MSID_H_R_FW_AimSlowed': ('MSID_H_R_Def_Avo', 'Halves Spd.', '速度减半。')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Aim', '瞄准')}
X = Build('aim'); S = X.S
assert (X.sf[5], X.sf[30], X.sf[33], X.sf[34], X.sf[38], X.sf[49], X.sf[61], X.sf[90], X.sf[119], X.sf[120], X.sf[130], X.sf[141]) == \
    ('コマンド名', '必要スキル', '必要スキル', '無効スキル', '効果', '重複数', '命中', '速さ', '同時習得スキル', '付与効果スキル', '配置確率', '発動エフェクト')
X.clone('SID_FW_リポストの構え', A)
for k in (E, R1, R2, R3): X.clone('SID_[e]魔力増幅[効果]', k)
X.clone('SID_騎兵有効', EFF); X.clone('SID_移動不能攻撃', G3); X.clone('SID_[e]FW_鬨の声[効果]', D3); X.clone('SID_[e]冥府への手招き[演出]', X0); X.clone('SID_[e]FW_祈り[印]', M)
X.st(A, 0, 'MSID_FW_Aim'); X.st(A, 2, 'MSID_H_FW_Aim'); X.st(A, 5, CMD); X.ls(A, 120, [M, E]); X.motion(A, '射弱')
X.nest(A, 30, [['SID_弓']]); X.st(A, 141, 'Bmap_StatusUp'); X.st(A, 144, 'MartialArts_Attack_AccuracyA')   # the bow arts' "accuracy" hit flash
X.st(A, 151, 'SE_ACT_Gambit_ZOC_Appear')
# 強制装備: none (cleared). The Riposte row this is cloned from force-equips IID_無し for the action; with that and 必要スキル
# SID_弓 the command left no status at all on the Bow Knight (Eden 2026-12-12, six runs), while a copy without the bow
# requirement did. Read as: with the bow put away the requirement fails when the effect is applied (not traced in the code).
# Without a forced item the unit keeps its bow for the gesture.
X.st(A, 124, None); assert X.sf[124] == '強制装備'
# Each status of this command has its own name (so the status list shows which rider was rolled).
# 有効行動 4095 (all bits, as the game's ailments and SID_[e]FW_鬨の声[効果]). Eden 2026-12-12: with SID_[e]魔力増幅[効果]'s 2959
# (bits 4, 5, 6, 10 clear) the statuses did nothing on the Bow Knight holding a bow (Hit stayed 234; Channel's status, the same
# clone, left her Mag at 44), while the same rows worked on The Blade (sword) and Channel on the Battle Monk (magic gauntlets).
# What each bit of 有効行動 stands for was NOT read from the code.
for k, h, nmk in ((E, 'MSID_H_R_FW_Aim', 'MSID_FW_Aim'), (R1, 'MSID_H_R_FW_AimEff', 'MSID_FW_AimEff'), (R2, 'MSID_H_R_FW_AimStop', 'MSID_FW_AimStop'), (R3, 'MSID_H_R_FW_AimSlow', 'MSID_FW_AimSlow')):
    X.st(k, 0, nmk); X.st(k, 2, h); X.ls(k, 3, []); X.zero_stats(k); X.nm(k, 49, 1); X.nm(k, 37, 4095); X.st(k, 154, 'IconCombatArts_Special')
    assert S.get(k, 52) == ['06'] and S.get(k, 53) == 1 and S.get(k, 19) == 2
X.nm(E, 61, 10); X.nm(E, 130, 0); X.ls(E, 119, [X0])
# The trigger is a separate hidden marker row, granted first, as Pray's (the status itself carried 0xFC in the first builds;
# that was not the cause of the missing status, see 有効行動 below, and was not retested after that fix).
X.st(M, 0, 'MSID_FW_Aim'); X.st(M, 2, 'MSID_H_R_FW_Aim'); X.nm(M, 130, 0xFC); assert S.get(M, 140) == 4 and S.get(M, 52) == ['03'] and S.get(M, 53) == 1
X.ls(R1, 119, [EFF]); X.ls(R2, 119, ['SID_移動不能攻撃']); X.ls(R3, 119, [G3])
X.nest(EFF, 33, []); X.nest(EFF, 34, [['SID_有効無効']]); assert S.get(EFF, 38) == 1 and S.get(EFF, 19) == 6
X.ls(G3, 120, [D3]); assert (S.get(G3, 19), S.get(G3, 21), S.get(G3, 23), S.get(G3, 24), S.get(G3, 25), S.get(G3, 40)) == (18, 1, 1021, 4, 1, 1)
X.st(D3, 0, 'MSID_FW_AimSlowed'); X.st(D3, 2, 'MSID_H_R_FW_AimSlowed'); X.zero_stats(D3); X.nm(D3, 90, 0.5); X.nm(D3, 130, 0)
assert S.get(D3, 52) == ['09'] and S.get(D3, 53) == 1 and S.get(D3, 8) == 7
X.st(X0, 0, 'MSID_FW_Aim'); X.nm(X0, 38, 31); X.ls(X0, 120, [E, R1, R2, R3])
# Second condition: distance to the foe (1020) >= 1, so that the unit's own self-targeted command cannot count as the hit.
# Eden 2026-12-12: a copy of [効果] + [解除] with this condition and no rider kept Hit +10 after the command. Whether the row
# without the condition would have fired on the command was not tested (the status loss of the first build had another cause,
# see the names above).
X.nm(X0, 27, 1020); X.nm(X0, 28, 4); X.nm(X0, 29, 1); assert (X.sf[27], X.sf[28], X.sf[29]) == ('引数１', '比較', '引数２')
assert (S.get(X0, 19), S.get(X0, 21), S.get(X0, 23), S.get(X0, 24), S.get(X0, 25), S.get(X0, 40)) == (18, 2, 1021, 4, 1, 3)
X.save(); X.jobs(A, JOBS); X.text(T, MENU); X.check(A, JOBS)
N = SK(G + 'Skill.bin')
for k in (A, M, E, R1, R2, R3, EFF, G3, D3, X0):
    print(k, {N.F[j][0] + (str(j) if 57 <= j <= 96 else ''): N.get(k, j) for j in range(len(N.F)) if N.get(k, j) not in (0, None, [], '', False, F1) and j not in (22, 26, 45)})
