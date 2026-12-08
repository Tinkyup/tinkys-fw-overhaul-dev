"""Owner 2026-12-07: "none of the normal no named enemies should get great sniper evasion. remove it from shadow seekers" / "nimble avo can
stay, reduce it to +10" / Evasion "should trigger at a flat rate": "10%, enemies only". MK = SID_FW_難易度_強化, in every class's 敵軍スキル (enemy armies
only, not with Original Difficulty): the enemy marker.
- SID_狙撃大回避: 無効スキル + [Shadow Seeker class marker and MK] (also covers bosses promoted to it). The named check is in elite_code.py.
- SID_軽身回避＋２０: 回避 20 -> 10, 引数0 +10.
- New SID_FW_敵_咄嗟の回避 (Evasion, flat 10%) replaces SID_咄嗟の回避 in the 敵軍スキル of 7 classes. Evasion / Evasion+ an enemy learned itself: off with MK;
  they bring the hidden SID_[e]FW_敵_咄嗟の回避 (10%, needs MK, off next to the class's one). Units without MK: no change.
- Owner 2026-12-08 ("enemy shadow seeker is still too overtuned", "shows +20 in text but the effect is +10"): the name's suffix 引数 -> MID_SkillPlus_10;
  Shadow Seeker's enemy Spd growth (Job 60, generic enemies) 80 -> 50 (base game 55), not given to other stats. Run after enemy_growth_lower.py.
Backups bak_avotuning/. Idempotent. Runs skill_tiers_fix.py and check_class_abilities.py."""
import sys, os, shutil, subprocess
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_avotuning/'; os.makedirs(BK, exist_ok=True)
for f in ('Skill.bin', 'Job.bin'):
    if not os.path.exists(BK + f): shutil.copy(G + f, BK + f)
S = SK(G + 'Skill.bin'); J = SK(G + 'Job.bin')
g, n, m, MK = 'SID_狙撃大回避', 'SID_軽身回避＋２０', 'SID_[e]FW_job_シャドーシーカー', 'SID_FW_難易度_強化'; assert m in S.rows and MK in S.rows
EV, VIS, HID = 'SID_咄嗟の回避', 'SID_FW_敵_咄嗟の回避', 'SID_[e]FW_敵_咄嗟の回避'
def nes(k, j, v):
    if (S.get(k, j) or []) != v: S.nested(k, j, v)
def ls(X, k, j, v):
    if (X.get(k, j) or []) != v: X.strs(k, j, v)
nes(g, 31, [[m, MK]])
S.num(n, 62, 10); ls(S, n, 3, ['+10'])
if S.get(n, 1) != 'MID_SkillPlus_10': S.sptr(n, 1, 'MID_SkillPlus_10')
for k in (VIS, HID):
    if k not in S.rows: S.clone(EV, k)
    S.num(k, 12, 0); S.num(k, 23, 1016); S.num(k, 24, 5); S.num(k, 25, 10); ls(S, k, 3, ['10', '+100']); ls(S, k, 119, [])
    if S.get(k, 154) != 'IconSkill_SID_咄嗟の回避': S.sptr(k, 154, 'IconSkill_SID_咄嗟の回避')
S.num(HID, 8, 0); nes(VIS, 31, []); nes(HID, 30, [['SID_歩兵', MK]]); nes(HID, 31, [[VIS]])
for k in (EV, EV + '＋'):
    nes(k, 31, [x for x in (S.get(k, 31) or []) if x != [MK]] + [[MK]]); ls(S, k, 119, [x for x in (S.get(k, 119) or []) if x != HID] + [HID])
S.save(G + 'Skill.bin')
for k in J.rows:
    if k and EV in (J.get(k, 16) or []): J.strs(k, 16, [VIS if x == EV else x for x in J.get(k, 16)])
assert J.F[60][0] == '速さ' and J.get('JID_シャドーシーカー', 60) in (80, 50); J.num('JID_シャドーシーカー', 60, 50)
J.save(G + 'Job.bin')
for s in (['skill_tiers_fix.py'], ['check_class_abilities.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + s[0]] + s[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    print(r.stdout.strip()[-160:])
for f in ('Skill.bin', 'Job.bin'):
    A, B = SK(BK + f), SK(G + f); print(f, 'new rows', set(B.rows) - set(A.rows), 'lost', set(A.rows) - set(B.rows))
    for k in B.rows:
        for j in range(len(B.F)):
            if k and k in A.rows and A.get(k, j) != B.get(k, j): print(' ', k, B.F[j][0], A.get(k, j), '->', B.get(k, j))
