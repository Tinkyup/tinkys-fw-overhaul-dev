"""Owner 2026-12-09: Halvin gets a second personal from level 1, "Juggler: cannot use range-1 axes. When using throwing axes, AS+5".
Only PID_ハルヴィン (強制スキル, so from her first level and in every save without edits; her story / enemy copies don't have it).
- SID_[e]FW_disp_Halvin_juggle: display row (clone of SID_[e]FW_disp_Halvin: inert, 配置確率 0xED, second personal row; entry also in
  hidden_display_data.py). It is also the ban marker: Item.bin 禁止スキル = [it] on every axe with 外射程 1 (種類 2, 77 rows). The equip
  check (main 0x6EEEC0, the gauntlet ban of 2026-11-25) refuses an item when the unit has one of its 禁止スキル. Axes with Rng 1-2 (所持スキル
  SID_投擲斧, 21 rows + 6 golem rows) stay usable.
- SID_[e]FW_Halvin_juggle: clone of SID_FW_P_斧包丁 (timing 2, 必要スキル [['SID_斧']], sealed by SID_個人スキル無効), stats cleared, AS +5
  (field 65). Because she can only equip throwing axes, "axe equipped" = "throwing axe equipped"; SID_斧 is the weapon-kind tag the game's
  own axe skills use, so the bonus doesn't depend on how SID_投擲斧 (an item 所持スキル) is matched.
Backups bak_juggler/ (first run). Idempotent. Runs skill_tiers_fix.py, check_class_abilities.py, skill_loop_check.py."""
import sys, os, struct, shutil, subprocess, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec']
import msbtx
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_juggler/'; os.makedirs(BK, exist_ok=True)
FS = ('GameData/Skill.bin', 'GameData/Person.bin', 'GameData/Item.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst')
for f in FS:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
H = {}; exec(open('/home/claude/p1rec/hidden_display_data.py').read()); D = [h for h in H if h[1] == 'Halvin_juggle'][0]; ICON = D[6]
A, V = 'SID_[e]FW_Halvin_juggle', 'SID_[e]FW_disp_Halvin_juggle'; N, HL = 'MSID_FW_Disp_Halvin_juggle', 'MSID_H_FW_Disp_Halvin_juggle'; PID = 'PID_ハルヴィン'
S = SK(G + 'Skill.bin')
for new, src in ((A, 'SID_FW_P_斧包丁'), (V, 'SID_[e]FW_disp_Halvin')):
    if new not in S.rows: S.clone(src, new)
for k in (A, V): S.sptr(k, 0, N); S.sptr(k, 2, HL); S.sptr(k, 154, ICON)
for j, v in ((8, 0), (12, 0), (57, 0), (58, 0), (61, 0), (63, 0), (65, 5), (140, 4)): S.num(A, j, v)
assert S.get(A, 30) == [['SID_斧']] and S.get(A, 31) == [['SID_個人スキル無効']] and S.get(A, 19) == 2
assert all(S.get(A, j) == 0 for j in range(57, 65)) and S.get(V, 130) == 0xED
S.save(G + 'Skill.bin')
P = SK(G + 'Person.bin'); f = P.get(PID, 13)
if A not in f:
    i = f.index('SID_[e]FW_disp_Halvin'); P.strs(PID, 13, f[:i] + [A] + f[i:] + [V]); P.save(G + 'Person.bin')
I = SK(G + 'Item.bin'); F = [x[0] for x in I.F]; T, O, B = F.index('種類'), F.index('外射程'), F.index('禁止スキル')
AX = [k for k in I.rows if k and k.startswith('IID_') and I.get(k, T) == 2 and I.get(k, O) == 1]
for k in AX:
    b = I.get(k, B) or []
    if V not in b: I.strs(k, B, b + [V])
I.save(G + 'Item.bin')
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, v, like in ((N, D[2 + n], 'MSID_FW_Disp_Halvin'), (HL, D[4 + n], 'MSID_H_FW_Disp_Halvin')):
        q = v.split('\n'); assert len(q) <= 3 and max(map(len, q)) <= (55, 24)[n] and (n == 0 or not any(c.isascii() and c.isalpha() for c in v)), v
        if l in M.labels: M.texts[M.labels[l]] = (v + '\0').encode()
        else: M.add(l, (v + '\0').encode(), like)
    open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
for c in (['skill_tiers_fix.py'], ['check_class_abilities.py', R], ['skill_loop_check.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + c[0]] + c[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]; print(r.stdout.strip()[-260:])
X, Y = SK(BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin'); assert {A, V} <= set(Y.rows) - set(X.rows)
print('skill rows new', set(Y.rows) - set(X.rows), '| old cells changed', sum(X.get(k, j) != Y.get(k, j) for k in X.rows if k for j in range(len(Y.F))))
X, Y = SK(BK + 'GameData_Item.bin'), SK(G + 'Item.bin')
ch = [(k, j) for k in X.rows if k for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)]
ch = [c for c in ch if not (c[0].startswith('IID_ダグザの棍棒＋') and c[1] == 36)]   # dagda_hit.py (later) sets their Hit
assert set(ch) == {(k, B) for k in AX} and set(X.rows) == set(Y.rows); print('items banned', len(AX), '| other item cells changed 0')
X, Y = SK(BK + 'GameData_Person.bin'), SK(G + 'Person.bin')
ch = [(k, j) for k in X.rows if k for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)]; assert ch == [(PID, 13)], ch; print('person', Y.get(PID, 13))
