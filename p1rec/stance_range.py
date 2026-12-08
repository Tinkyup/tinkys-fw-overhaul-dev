"""Owner 2026-12-07: "approve on the stances (just make them add +1 range on whichever personal they have at the time - if have base
then 2->3 if have prestige the 3->4)". Patch-Up / Brave-Assist / Caretaker Stance (Ultand, Gaitz, Diego).
Base: unchanged, the stance status grants the + tier (3 spaces). Prestige: the prestige row is a marker (timing 0, no range) that
co-learns the hidden aura SID_[e]FW_P_x[周囲] (range 3); the status also grants SID_[e]FW_P_x[構え] (range 4). Both need the marker;
[周囲] has [構え] in 無効スキル, so only one aura runs. Layout as SID_FW_P_闇呼び.
Never let two rows name each other in 必要 / 無効スキル: 0x849E00 evaluates the named skill's own lists too, so it recurses until the
stack is full (crash 2026-12-08, first version of this script: stance_range.before_loop.py). Checked by skill_loop_check.py.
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
    pr, new, st, art = 'SID_FW_P_' + x, 'SID_[e]FW_P_%s[構え]' % x, 'SID_[e]%sの構え[効果]' % x, 'SID_%sの構え' % x; near = 'SID_[e]FW_P_%s[周囲]' % x; NEW += [new, near]
    assert S.get('SID_' + x, 47) == 2 and S.get('SID_%s＋' % x, 47) == 3 and (S.get(pr, 46), S.get(pr, 47)) in ((1, 3), (0, 0))
    for k in (new, near):
        if k not in S.rows: S.clone(pr if S.get(pr, 47) else new, k)
    for k, far, off in ((new, 4, []), (near, 3, [[new]])):
        S.num(k, 8, 0); S.num(k, 12, 0); S.num(k, 19, 14); S.num(k, 46, 1); S.num(k, 47, far)
        if S.get(k, 30) != [[pr]]: S.nested(k, 30, [[pr]])
        if S.get(k, 31) != [['SID_個人スキル無効']] + off: S.nested(k, 31, [['SID_個人スキル無効']] + off)
        if S.get(pr, 120) and S.get(k, 120) != S.get(pr, 120): S.strs(k, 120, S.get(pr, 120))
    assert S.get(new, 120) and S.get(new, 120) == S.get(near, 120)
    for j in (19, 46, 47): S.num(pr, j, 0)
    if S.get(pr, 120): S.strs(pr, 120, [])
    if S.get(pr, 119) != [near]: assert not S.get(pr, 119); S.strs(pr, 119, [near])
    if S.get(pr, 31) != [['SID_個人スキル無効']]: S.nested(pr, 31, [['SID_個人スキル無効']])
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
for s in (['skill_tiers_fix.py'], ['check_class_abilities.py', R], ['skill_loop_check.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + s[0]] + s[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    print(r.stdout.strip()[-400:])
A, B = SK(BK + 'GameData_Skill.bin'), SK(P); num = lambda T, k: struct.unpack_from('<H', T.K.data, T.o(k) + 0x16)[0]
assert set(NEW) <= set(B.rows) - set(A.rows) and not set(A.rows) - set(B.rows)
for k in B.rows:
    if k and k in A.rows:
        for j in range(len(B.F)):
            if A.get(k, j) != B.get(k, j): print(k, B.F[j][0], A.get(k, j), '->', B.get(k, j))
ns = [num(B, k) for k in B.rows if k]; print('numbers unique', len(ns) == len(set(ns)), 'max', max(ns), 'pad', num(B, 'SID_[e]FW_zz_exclpad'), 'new', [num(B, k) for k in NEW],
      'renumbered', sum(num(A, k) != num(B, k) for k in A.rows if k))
