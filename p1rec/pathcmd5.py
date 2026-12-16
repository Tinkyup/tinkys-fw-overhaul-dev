"""Owner 2026-12-13: Caladrius and High Savant get "Dual Wield": the stance lets the unit equip a weapon and magic at once;
when it attacks (or is attacked by a foe in range of both) it attacks with the weapon first, then follows up with magic;
entering the stance has VFX/AFX as Riposte; the stance looks like the magic idle with one hand holding the weapon.
"Backstab, rev up and dual wield all take effect the next turn of the unit enabling it, and can not be used again until the unit
has attacked with the buff effect".
Built here (my choice, a data version; the full spec needs a per-strike weapon switch in the combat code, not built):
  SID_FW_双持 (Dual Wield) -> status SID_[e]FW_双持[効果]: map-long (周期 01 寿命 0, as Backstab), 同時習得 the game's
    SID_２連続攻撃[戦技] (2 strikes in a row, as Magic Combo / Double Attack) + SID_魔法攻撃効果 / SID_魔法防御効果 (the strikes
    are magic: Mag against Res, as SID_マジックコンボ). 無効スキル = the status (no reuse while held); duel_code.py's ATK removes it
    after the unit's attack. Map effect 144 Bmap_BrazeArts_BelAuraA_MagicResistance_Burst_Start, sound Riposte's, status aura
    Bmap_BrazeArts_BelAuraA_MagicResistance_Loop. Gesture 補助, BMAP motion BmapArtsM.
NOT built: equipping a weapon and a tome at once, the weapon-then-magic order, the counter rule, the stance idle.
Job.bin 戦技スキル of JID_カラドリオス, JID_カラドリオス下馬, JID_ハイエピタフ, JID_ハイエピタフ下馬. Text: USen + CNzh.
Backup bak_pathcmd5/. In place, idempotent. ORDER: after cmd_fx2_1213.py; then repair_hammer_code.py (GEST) and duel_code.py (ATK)."""
import sys, struct
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
DW, DWE = 'SID_FW_双持', 'SID_[e]FW_双持[効果]'
JOBS = ['JID_カラドリオス', 'JID_カラドリオス下馬', 'JID_ハイエピタフ', 'JID_ハイエピタフ下馬']
CMD = 'MID_BtlMenu_Skill_DualWield'
T = {'MSID_FW_DualWield': ('MSID_Guard', 'Dual Wield', '双持'),
     'MSID_H_FW_DualWield': ('MSID_H_Guard', "Equip a weapon and choose a black or white attack\nspell. The unit's next attack strikes twice, first\nwith its weapon, then with the spell (costs 1 use).",
                             '选择要装备的武器与攻击型黑魔法或白魔法。\n下次攻击时连续攻击2次，先使用武器，\n再以所选魔法追击（消耗1次使用次数）。'),
     'MSID_H_R_FW_DualWield': ('MSID_H_R_Def_Avo', 'Next attack uses a weapon, then the chosen spell.', '下次攻击连续攻击2次，先用武器再用所选魔法。')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Dual Wield', '双持')}
if sys.argv[1:] == ['--text-only']:
    Build('dw_white_text').text(T, {})
    sys.exit(0)
X = Build('pathcmd5'); S = X.S
assert [X.sf[j] for j in (5, 31, 49, 52, 53, 119, 120, 141, 144, 147, 148, 151, 152, 154)] == \
    ['コマンド名', '無効スキル', '重複数', '周期', '寿命', '同時習得スキル', '付与効果スキル', '発動エフェクト', '命中エフェクト', '戦闘モーション',
     'BMAPモーション', '発動サウンド', '状態エフェクト', '表示アイコン']
for k in ('SID_２連続攻撃[戦技]', 'SID_魔法攻撃効果', 'SID_魔法防御効果'): assert k in S.rows, k
def cyc(k, b):
    if S.get(k, 52) == ['%02x' % b]: return
    a = S.o(k) + S.F[52][3]; arr = S.K.append(bytes([b]) + bytes(7))
    struct.pack_into('<HH', S.K.data, a, 1, 1); S.K.set_ptr(a + 8, ('d', arr))
X.clone('SID_FW_リポストの構え', DW); X.clone('SID_[e]FW_集中[効果]', DWE)
X.st(DW, 0, 'MSID_FW_DualWield'); X.st(DW, 2, 'MSID_H_FW_DualWield'); X.st(DW, 5, CMD); X.ls(DW, 120, [DWE])
X.st(DW, 147, '補助')
X.st(DW, 148, 'BmapArtsM'); X.st(DW, 141, 'Bmap_BrazeArts_BelAuraA_MagicResistance_Burst_Start')
X.st(DW, 144, 'Bmap_BrazeArts_BelAuraA_MagicResistance_Burst_Start'); X.st(DW, 151, 'SE_ACT_Gambit_ZOC_Appear')
X.st(DWE, 0, 'MSID_FW_DualWield'); X.st(DWE, 2, 'MSID_H_R_FW_DualWield'); X.ls(DWE, 3, []); X.zero_stats(DWE); X.nm(DWE, 49, 1)
X.st(DWE, 152, 'Bmap_BrazeArts_BelAuraA_MagicResistance_Loop'); X.st(DWE, 154, 'IconCombatArts_Special'); X.nm(DWE, 130, 0); X.nm(DWE, 37, 4095)
cyc(DWE, 1); X.nm(DWE, 53, 0); X.ls(DWE, 119, ['SID_２連続攻撃[戦技]'])   # 2026-12-13 v2: the magic strike is chosen per strike by duel_code.py DWM
if S.get(DW, 31) != [[DWE]]: S.nested(DW, 31, [[DWE]])
assert S.get(DWE, 19) == 2 and S.get(DW, 9) == 1 and S.get(DW, 10) == 3
X.save()
X.jobs(DW, JOBS)
X.text(T, MENU)
X.check(DW, JOBS)
N = SK(G + 'Skill.bin')
for k in (DW, DWE):
    print(k, {N.F[j][0] + (str(j) if 57 <= j <= 96 else ''): N.get(k, j) for j in range(len(N.F)) if N.get(k, j) not in (0, None, [], '', False, F1) and j not in (22, 26, 45)})
