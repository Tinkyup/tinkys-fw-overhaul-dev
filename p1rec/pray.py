"""Owner 2026-12-12 (path commands, white magic): "White magic - pray - increase dodge and rsl of allies within 2 spaces by
100% (need proper map effects and sound and praying animation)"; "Rsl is in game magic defense not res stat , like prt".
Classes approved on the card "Approve these defaults for Aim, Channel and Pray while you sleep?" (option "Approve the
defaults", 2026-12-12): Priest, Bishop, Wiseman, and the Avatar. The card said until the user's next phase; the owner then
wrote "Pray should also only last through the units next combat?" (2026-12-12), so the buff is 周期 06 寿命 1.
"dodge" = Ddg (必避): the owner chose "Ddg (必避)" on the card "Choose which stat Pray's 'dodge' doubles: Avo or Ddg?" (2026-12-12).
Rows (Skill.bin):
  SID_FW_祈り            command, clone of SID_FW_リポストの構え (self-target command played on the map). 付与効果スキル = the
                         marker. Gesture 補助 (モーション sheet key -> 'Rod', the staff's raised hand) as 戦闘モーション and
                         BMAPモーション; the command scene lets it through only with repair_hammer_code.py's HKA / HKB list.
  SID_[e]FW_祈り[印]     hidden marker on the user, clone of SID_[e]FW_鬨の声[済], 周期 03 寿命 1, 配置確率 0xFD = trigger of
                         warcry_taunt_code.py's HKP: every friendly unit within RANGE tiles of the user (not the user) gets the
                         buff row through 0x6CC220.
  SID_[e]FW_祈り[効果]   the buff, clone of SID_[e]FW_リポストの構え[能力] (timing 2 status; 周期 set to 06, 寿命 1 = through that ally's next combat): 必避 x2.0 (field 73, Ddg)
                         and 魔防 x2.0 (field 69, the combat stat Rsl), 重複数 1. Precedents for float multipliers on a timing 2
                         status: SID_[e]FW_P_順応[効果] (命中 / 回避), SID_[e]一閃[防御半減] (物防 / 魔防).
The user does not get the buff ("allies within 2 spaces", as the game words its own auras).
Text: Skill.msbt and System_Bmap.msbt, USen and CNzh (package.sh copies USen to EUen). Job.bin: 戦技スキル of the four classes.
Backup bak_pray/. In place, idempotent. ORDER: before warcry_taunt_code.py (it reads the range from this script) and before
repair_hammer_code.py. Run cmd_mapmotion-style flags are set here (表示 0x203 comes with the clone)."""
import sys
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
RANGE = 2
AVO = '必避'   # Ddg, the owner's choice on the card
A, M, B = 'SID_FW_祈り', 'SID_[e]FW_祈り[印]', 'SID_[e]FW_祈り[効果]'
JOBS = ['JID_プリースト', 'JID_ビショップ', 'JID_ワイズマン', 'JID_ジ・アヴァタール']
CMD = 'MID_BtlMenu_Skill_Pray'
T = {'MSID_FW_Pray': ('MSID_Guard', 'Pray', '祈祷'),
     'MSID_H_FW_Pray': ('MSID_H_Guard', "Multiplies Ddg and Rsl of allies within 2 spaces\nby 2 through their next combat.",
                        '使周围2格内的我方必避、耐魔\n变为2倍。\n（战斗1次后复原）'),
     'MSID_H_R_FW_Pray': ('MSID_H_R_Def_Avo', 'Multiplies Ddg and Rsl by 2 through next combat.', '必避、耐魔变为2倍。\n（战斗1次后复原）')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Pray', '祈祷')}
X = Build('pray'); S = X.S
assert (X.sf[5], X.sf[30], X.sf[49], X.sf[53], X.sf[69], X.sf[71], X.sf[120], X.sf[130], X.sf[141], X.sf[144], X.sf[151]) == \
    ('コマンド名', '必要スキル', '重複数', '寿命', '魔防', '回避', '付与効果スキル', '配置確率', '発動エフェクト', '命中エフェクト', '発動サウンド')
assert S.F[69][1] == S.F[71][1] == 'float' and X.sf[73] == '必避'
X.clone('SID_FW_リポストの構え', A); X.clone('SID_[e]FW_鬨の声[済]', M); X.clone('SID_[e]FW_リポストの構え[能力]', B)
X.st(A, 0, 'MSID_FW_Pray'); X.st(A, 2, 'MSID_H_FW_Pray'); X.st(A, 5, CMD); X.ls(A, 120, [M]); X.motion(A, '補助')
X.st(A, 141, 'Bmap_Skill_Heal_GoddessGrace_Hit')   # the game's own holy-light map effect (SID_女神の恩寵 rows use it as 発動エフェクト)
X.st(A, 144, 'MartialArts_StatusUP_00')            # as Riposte: the buff flash on the command's target (the user)
X.st(A, 151, 'SE_ACT_LD_Summon_BrazeArts_Song_P_Trigger')   # the player-side song start sound (SID_熱狂の歌 family); not heard by me
assert S.get(A, 8) == 2 and S.get(A, 9) == 1 and S.get(A, 10) == 3 and S.get(A, 140) & 0x204 == 0x200, (S.get(A, 9), S.get(A, 140))
X.st(M, 0, 'MSID_FW_Pray'); X.st(M, 2, 'MSID_H_R_FW_Pray'); X.nm(M, 130, 0xFD); X.nm(M, 49, 1); X.nm(M, 53, 1)
if S.get(M, 52) != ['03']:
    a = S.o(M) + S.F[52][3]; arr = S.K.append(bytes([3]) + bytes(7)); struct.pack_into('<HH', S.K.data, a, 1, 1); S.K.set_ptr(a + 8, ('d', arr))
assert S.get(M, 52) == ['03'] and S.get(M, 140) == 4, (S.get(M, 52), S.get(M, 140))
X.st(B, 0, 'MSID_FW_Pray'); X.st(B, 2, 'MSID_H_R_FW_Pray'); X.ls(B, 3, []); X.zero_stats(B)
X.nm(B, X.ix(AVO, 1), 2.0); X.nm(B, 69, 2.0); X.nm(B, 49, 1); X.nm(B, 130, 0)
# Owner 2026-12-12: "Pray should also only last through the units next combat?" -> 周期 06 寿命 1 (as Channel / Aim), was 03
if S.get(B, 52) != ['06']:
    a = S.o(B) + S.F[52][3]; arr = S.K.append(bytes([6]) + bytes(7)); struct.pack_into('<HH', S.K.data, a, 1, 1); S.K.set_ptr(a + 8, ('d', arr))
assert S.get(B, 52) == ['06'] and S.get(B, 53) == 1 and S.get(B, 19) == 2
X.nm(B, 37, 4095)   # 有効行動: all bits; see aim.py (2959 / 2623 did nothing on a unit holding a bow, Eden 2026-12-12)
X.save(); X.jobs(A, JOBS); X.text(T, MENU); X.check(A, JOBS)
N = SK(G + 'Skill.bin')
for k in (A, M, B):
    print(k, {N.F[j][0] + (str(j) if 57 <= j <= 96 else ''): N.get(k, j) for j in range(len(N.F)) if N.get(k, j) not in (0, None, [], '', False, F1) and j not in (22, 26, 45)})
