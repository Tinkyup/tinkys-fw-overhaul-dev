"""Class growth paths for Caladrius, Dancer and Blacksmith, and Caladrius loses Combat Arts +1 (owner 2026-12-06: "add
caladrius' path (mag, spd focused), dancer's path (spd, cha focused) and blacksmith's path (str, mag, dex focused) for each
class based on war elephant. Remove combat art +1 for caladrius"; numbers approved in the session: Dancer / Blacksmith as
proposed, Caladrius "+15 mag, +10 str, +10 spd, +5 HP, +10 Res"; removal "Approve").
Model: SID_戦象兵の道 (Elephant Rider's Path, unchanged base-game row): 種類 11 shown ability, name MSID_ElephantRoad, help
MSID_H_ElephantRoad ("Unit's growth rate increases with level."), learn-with SID_[e]戦象兵の道[LV45] = timing 2, condition
引数1 1015 (level) 比較 4 (>=) 45, growth fields Skill 108-118 (HP 力 魔力 技 速さ 幸運 守備 魔防 魅力 視界 移動) HP/力/技/守備/魔防 +10.
New rows (clones of those two; growth fields set to the table below, every other growth 0; condition kept):
  SID_FW_神鸵兵の道 + SID_[e]FW_神鸵兵の道[LV45]  Caladrius   HP 5, Str 10, Mag 15, Spd 10, Res 10
  SID_FW_舞者の道   + SID_[e]FW_舞者の道[LV45]    Dancer      Dex 10, Spd 15, Lck 10, Cha 15
  SID_FW_鍛冶師の道 + SID_[e]FW_鍛冶師の道[LV45]  Blacksmith  HP 5, Str 15, Mag 15, Dex 15
  Names (Skill.msbt, new labels copied like MSID_ElephantRoad): Caladrius's Path / 神鸵兵之道, Dancer's Path / 舞者之道,
  Blacksmith's Path / 锻造师之道 (CN class names from Job.msbt, pattern 战象兵之道). Help: the Elephant's own label.
Job.bin 所持スキル: the path goes after the class's last named ability (before the hidden class marker / helpers), on
JID_カラドリオス + JID_カラドリオス下馬, JID_踊り子, JID_鍛冶師; SID_戦技装備＋１ removed from both Caladrius rows.
Then skill_tiers_fix.py and check_class_abilities.py. Backups p1rec/bak_classpaths/ (first run); always rebuilds from them;
checks: Job / Skill rows other than the planned ones equal the backup."""
import sys, os, shutil, subprocess, zstandard
for p in ('/home/claude', '/home/claude/work72'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_classpaths/'
os.makedirs(BK, exist_ok=True)
FILES = {'Skill.bin': G + 'Skill.bin', 'Job.bin': G + 'Job.bin',
         'USen_Skill.msbt.zst': R + 'Msg/USen/Skill.msbt.zst', 'CNzh_Skill.msbt.zst': R + 'Msg/CNzh/Skill.msbt.zst'}
for n, p in FILES.items():
    if not os.path.exists(BK + n): shutil.copy(p, BK + n)
    shutil.copy(BK + n, p)
GF = {'HP': 108, '力': 109, '魔力': 110, '技': 111, '速さ': 112, '幸運': 113, '守備': 114, '魔防': 115, '魅力': 116, '視界': 117, '移動': 118}
PATHS = [  # (main row, sub row, msbt label, EN, CN, growths, jobs)
    ('SID_FW_神鸵兵の道', 'SID_[e]FW_神鸵兵の道[LV45]', 'MSID_FW_CaladriusRoad', "Caladrius's Path", '神鸵兵之道',
     {'HP': 5, '力': 10, '魔力': 15, '速さ': 10, '魔防': 10}, ['JID_カラドリオス', 'JID_カラドリオス下馬']),
    ('SID_FW_舞者の道', 'SID_[e]FW_舞者の道[LV45]', 'MSID_FW_DancerRoad', "Dancer's Path", '舞者之道',
     {'技': 10, '速さ': 15, '幸運': 10, '魅力': 15}, ['JID_踊り子']),
    ('SID_FW_鍛冶師の道', 'SID_[e]FW_鍛冶師の道[LV45]', 'MSID_FW_BlacksmithRoad', "Blacksmith's Path", '锻造师之道',
     {'HP': 5, '力': 15, '魔力': 15, '技': 15}, ['JID_鍛冶師'])]
for *_, g, _j in PATHS: assert sum(g.values()) == 50
# ---- Skill.bin
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
assert all(S.F[i][0] == k for k, i in GF.items()) and sf[119] == '同時習得スキル'
EM, ES = 'SID_戦象兵の道', 'SID_[e]戦象兵の道[LV45]'
assert S.get(EM, 119) == [ES] and S.get(ES, 23) == 1015 and S.get(ES, 24) == 4 and S.get(ES, 25) == 45
for main, sub, lab, en, cn, g, jobs in PATHS:
    S.clone(ES, sub)
    for k, i in GF.items(): S.num(sub, i, g.get(k, 0))
    S.clone(EM, main); S.sptr(main, 0, lab); S.strs(main, 119, [sub])
S.save(G + 'Skill.bin')
# ---- Skill.msbt names
C = zstandard.ZstdCompressor(level=19)
for lang, col in (('USen', 3), ('CNzh', 4)):
    fn = FILES[lang + '_Skill.msbt.zst']; M, _ = msbtx.load(fn)
    for row in PATHS: M.add(row[2], (row[col] + '\0').encode(), 'MSID_ElephantRoad')
    open(fn, 'wb').write(C.compress(M.encode()))
# ---- Job.bin
J = SK(G + 'Job.bin'); jf = [f[0] for f in J.F]; OWN = jf.index('所持スキル')
S = SK(G + 'Skill.bin')
named = lambda s: s in S.rows and S.get(s, 0) and not s.startswith('SID_[e]')
for main, sub, lab, en, cn, g, jobs in PATHS:
    for j in jobs:
        own = list(J.get(j, OWN) or []); assert main not in own
        if j.startswith('JID_カラドリオス'): assert 'SID_戦技装備＋１' in own; own.remove('SID_戦技装備＋１')
        last = max(i for i, s in enumerate(own) if named(s)); own.insert(last + 1, main)
        J.strs(j, OWN, own)
J.save(G + 'Job.bin')
for sc in ('skill_tiers_fix.py', 'check_class_abilities.py'):
    a = [R[:-1]] if sc == 'check_class_abilities.py' else []
    r = subprocess.run(['python3', '/home/claude/p1rec/' + sc] + a, capture_output=True, text=True)
    print(sc, r.returncode, r.stdout.strip().splitlines()[-1:] if r.stdout.strip() else r.stderr[-300:]); assert r.returncode == 0
# ---- checks against the backups
B, N = SK(BK + 'Job.bin'), SK(G + 'Job.bin'); JOBS = {j for row in PATHS for j in row[6]}
assert list(B.rows) == list(N.rows)
for k in B.rows:
    for j in range(len(B.F)):
        if k in JOBS and j == OWN: continue
        assert B.get(k, j) == N.get(k, j), (k, B.F[j][0])
B, N = SK(BK + 'Skill.bin'), SK(G + 'Skill.bin'); NEW = {r for row in PATHS for r in row[:2]}
assert set(N.rows) - set(B.rows) == NEW and set(B.rows) <= set(N.rows)
for k in B.rows:
    for j in range(len(B.F)): assert B.get(k, j) == N.get(k, j), (k, B.F[j][0])
for row in PATHS:
    print(row[0], N.get(row[0], 0), N.get(row[0], 2), N.get(row[0], 119), {k: N.get(row[1], i) for k, i in GF.items() if N.get(row[1], i)},
          'cond', [N.get(row[1], i) for i in (23, 24, 25)])
J = SK(G + 'Job.bin')
for j in sorted(JOBS): print(j, J.get(j, OWN))
