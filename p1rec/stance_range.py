"""Owner 2026-12-07: "approve on the stances (just make them add +1 range on whichever personal they have at the time - if have base
then 2->3 if have prestige the 3->4)". Patch-Up / Brave-Assist / Caretaker Stance (Ultand, Gaitz, Diego).
Base: unchanged, the stance status grants the + tier (3 spaces). Prestige: the status also grants a hidden row
SID_[e]FW_P_x[構え] = clone of the prestige row with 外射程 4, 種類 0, 習得優先 0, 必要スキル = the prestige row; the prestige row gets it in
無効スキル, so only one of the two auras runs (both tests read the unit's skill bit set: 0x849E00).
Text USen / CNzh: "by 1 space". Backups bak_stancerange/ (first run). Idempotent. Runs skill_tiers_fix.py and check_class_abilities.py.
Order: after prestige_data.py / prestige_skills.py (they rebuild the prestige rows)."""
import sys, os, shutil, subprocess, struct, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = R + 'GameData/Skill.bin'; BK = '/home/claude/p1rec/bak_stancerange/'; os.makedirs(BK, exist_ok=True)
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
FAM = {'応急手当': ('FirstAidFormation', 'Patch Up', 'Prestige Triage', '急救'), '助太刀': ('BackupFormation', 'Brave Assist', 'Prestige Assist', '帮手'),
       '用心棒': ('BodyguardFormation', 'Caretaker', 'Prestige Caretaker', '保镖')}
S = SK(P); NEW = []
for x, t in FAM.items():
    pr, new, st, art = 'SID_FW_P_' + x, 'SID_[e]FW_P_%s[構え]' % x, 'SID_[e]%sの構え[効果]' % x, 'SID_%sの構え' % x; NEW.append(new)
    assert S.get('SID_' + x, 47) == 2 and S.get('SID_%s＋' % x, 47) == 3 and S.get(pr, 47) == 3 and S.get(pr, 46) == 1
    if new not in S.rows: S.clone(pr, new)
    S.num(new, 8, 0); S.num(new, 12, 0); S.num(new, 47, 4)
    if S.get(new, 30) != [[pr]]: S.nested(new, 30, [[pr]])
    if [new] not in S.get(pr, 31): S.nested(pr, 31, S.get(pr, 31) + [[new]])
    if S.get(new, 31) != [['SID_個人スキル無効']]: S.nested(new, 31, [['SID_個人スキル無効']])
    if S.get(st, 119) != ['SID_%s＋' % x, new]: S.strs(st, 119, ['SID_%s＋' % x, new])
    for k in (st, art):
        if S.get(k, 3) != ['3']: S.strs(k, 3, ['3'])
S.save(P)
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, b, pn, c in FAM.values():
        en = 'Extends range of %s or %s by\n1 space' % (b, pn); cn = '“%s”或“荣耀·%s”的范围\n增加1格。' % (c, c)
        for lab, v in (('MSID_H_' + l, (en + " until unit's next phase.", cn + '\n（持续到自己的下一个行动阶段）')), ('MSID_H_R_' + l, (en + '.', cn))):
            q = v[n].split('\n'); assert len(q) <= 3 and max(map(len, q)) <= (55, 24)[n], v
            assert n == 0 or not any(z.isascii() and z.isalpha() for z in v[n])
            M.texts[M.labels[lab]] = v[n].encode() + b'\0'
    open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
for s in (['skill_tiers_fix.py'], ['check_class_abilities.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + s[0]] + s[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    print(r.stdout.strip()[-400:])
A, B = SK(BK + 'GameData_Skill.bin'), SK(P); num = lambda T, k: struct.unpack_from('<H', T.K.data, T.o(k) + 0x16)[0]
assert set(B.rows) - set(A.rows) == set(NEW) and not set(A.rows) - set(B.rows)
for k in B.rows:
    if k and k in A.rows:
        for j in range(len(B.F)):
            if A.get(k, j) != B.get(k, j): print(k, B.F[j][0], A.get(k, j), '->', B.get(k, j))
ns = [num(B, k) for k in B.rows if k]; print('numbers unique', len(ns) == len(set(ns)), 'max', max(ns), 'pad', num(B, 'SID_[e]FW_zz_exclpad'), 'new', [num(B, k) for k in NEW],
      'renumbered', sum(num(A, k) != num(B, k) for k in A.rows if k))
