"""Owner 2026-12-10: War Cry shows "Miss" "on every enemy in range" (the debuff still applies). Inferred cause (not traced in code):
the debuff SID_[e]FW_鬨の声[効果] is a clone of an ally song status (種類 0, 表示 44), while every status the game puts on foes is a
状態異常 row: 種類 7, 表示 140 (Slow SID_鈍化, Sap SID_虚脱, Seal, ...; 143 / 141 / 132 for Poison, Confusion, Freeze), 同時習得
starting with SID_状態異常. Owner approved on the card: "Approve: make it a status ailment" (it can then be cured like other
ailments and blocked by ailment immunity).
Change (Skill.bin, in place, idempotent), SID_[e]FW_鬨の声[効果] only: 種類 0 -> 7, 表示 44 -> 140, 同時習得スキル [] -> [SID_状態異常].
Stats, 周期 09 / 寿命 1, 配置確率 0xF8 (warcry_taunt_code.py's trigger) unchanged. Run after war_cry.py.
Backup bak_warcryailment/Skill.bin (first run). Not tested in game."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_warcryailment/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
E = 'SID_[e]FW_鬨の声[効果]'
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
assert (sf[8], S.F[8][1], sf[119], S.F[119][1], sf[140], S.F[140][1]) == ('種類', 'u8', '同時習得スキル', 'data[]', '表示', 'b16')
assert S.get('SID_鈍化', 8) == 7 and S.get('SID_鈍化', 140) == 140 and S.get('SID_鈍化', 119)[0] == 'SID_状態異常'
assert S.get(E, 130) == 0xF8
if S.get(E, 8) != 7: S.num(E, 8, 7)
if S.get(E, 140) != 140: S.num(E, 140, 140)
if (S.get(E, 119) or []) != ['SID_状態異常']: S.strs(E, 119, ['SID_状態異常'])
S.save(G + 'Skill.bin')
B = SK(BK + 'Skill.bin'); N = SK(G + 'Skill.bin')
diff = [(k, N.F[j][0], B.get(k, j), N.get(k, j)) for k in N.rows for j in range(len(N.F)) if N.get(k, j) != (B.get(k, j) if k in B.rows else None)]
for d in diff: print(d)
assert all(d[0] == E for d in diff) and len(N.rows) == len(B.rows), diff
print('war cry ailment: ok', len(diff), 'cells')
