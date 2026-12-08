"""Owner 2026-12-08: "add to direct hit effect: separate str roll, hit +30/40/50". New rows SID_[e]直撃[命中] / （改）[命中] / （極）[命中] (clones of the game's
SID_[e]勝利の風[命中]: timing 8, own strike, roll of 100 < Str), same 必要スキル as the damage row (SID_魔腕使用 + that tier), in the tier's 同時習得スキル (no save edits).
Help: own text per tier with both effects. Backups bak_directhit/ (first run). Idempotent. Runs skill_tiers_fix.py, check_class_abilities.py, skill_loop_check.py."""
import sys, os, shutil, subprocess, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
import msbtx
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; F = R + 'GameData/Skill.bin'; BK = '/home/claude/p1rec/bak_directhit/'; os.makedirs(BK, exist_ok=True)
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
TI = (('SID_直撃', '', 10, 30, 'MSID_H_FW_DirectHit1'), ('SID_直撃＋', '（改）', 15, 40, 'MSID_H_FWMOD_034'), ('SID_直撃＋＋', '（極）', 20, 50, 'MSID_H_FWMOD_035'))
S = SK(F); assert S.F[61][0] == '命中'; NEW = []; OLD = []
for t, x, dmg, hit, h in TI:
    d, n = 'SID_[e]直撃%s[効果]' % x, 'SID_[e]直撃%s[命中]' % x; NEW.append(n); OLD += [t, d]
    assert S.get(d, 57) == dmg and S.get(d, 30) == [['SID_魔腕使用', t]]
    if n not in S.rows: S.clone('SID_[e]勝利の風[命中]', n)
    S.sptr(n, 0, 'MSID_DirectHit'); S.sptr(n, 154, 'IconSkill_SID_直撃'); S.num(n, 25, 1001); S.num(n, 61, hit); S.num(n, 37, S.get(d, 37))
    if S.get(n, 30) != S.get(d, 30): S.nested(n, 30, S.get(d, 30))
    if S.get(t, 119) != [d, n]: S.strs(t, 119, [d, n])
    for k in (t, d): S.sptr(k, 2, h)
S.save(F)
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for t, x, dmg, hit, h in TI:
        v = ('When attacking with Blaze Arts, deals +%d damage\nand grants Hit+%d.\nTrigger %% = Str for each effect.', '使用圣焰战技攻击时，\n有力量%%几率伤害+%d，\n另有力量%%几率命中+%d。')[n] % (dmg, hit)
        q = v.split('\n'); assert len(q) <= 3 and max(map(len, q)) <= (55, 24)[n]
        if h in M.labels: M.texts[M.labels[h]] = (v + '\0').encode()
        else: M.add(h, (v + '\0').encode(), 'MSID_H_DirectHit')
    open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
for c in (['skill_tiers_fix.py'], ['check_class_abilities.py', R], ['skill_loop_check.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + c[0]] + c[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]; print(r.stdout.strip()[-200:])
X, Y = SK(BK + 'GameData_Skill.bin'), SK(F); print('new rows', set(Y.rows) - set(X.rows))
print('changed', [(k, Y.F[j][0], X.get(k, j), Y.get(k, j)) for k in X.rows if k for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)])
for k in NEW: print(k, {Y.F[j][0] + '/%d' % j: Y.get(k, j) for j in range(len(Y.F)) if Y.get(k, j) not in (None, 0, '', [], 1065353216)})
