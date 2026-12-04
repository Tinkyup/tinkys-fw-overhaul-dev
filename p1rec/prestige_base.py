"""Owner 2026-12-04 (prestige review, design/prestige_abilities.md, "approve all with my notes"): base ability changes.
- Maxim, Blink of an Eye: Avo+50 -> Avo+30 (SID_[e]瞬転[効果] field 62 回避). Lechner's learned copy SID_FW_瞬転_習得 uses the
  same effect rows and help text, so it changes too.
- Dante, Stage Directions: 5 -> 4 spaces (外射程 47 of SID_戦場の作劇 / ＋ / ＋＋: the three share one help text; only the
  base is in a learnset, LID_ダンテ Lv 1).
- Eshmel, Light of Salvation: 5 -> 4 spaces (SID_救世の光 外射程 47 and its text argument 引数0; SID_救世の光＋ is in no
  learnset and stays).
- Solel: Herald of the Games goes back to his personal abilities (Person 強制スキル gets SID_[e]FW_Solel_herald and its
  display row SID_[e]FW_disp_Solel again, as before solel_herald_learn.py); Divine Awakening (SID_神力の覚醒, all stats
  +5) leaves 強制スキル and becomes his learned, equippable Lv 1 ability: SID_FW_神力の覚醒_習得 = clone with 種類 1
  (ability) and 習得優先 0, as solel_herald_learn.py did for Herald; LID_ソレル's Lv 1 row now points to it.
  hidden_display_data.py lists Solel's Herald again.
Not here (later batches): Cirnesh's Killing Angle and Ganshin's Furnace Heart redesigns.
Text: Skill.msbt USen / CNzh (Avo / 回避 +50 -> +30; 5 / 4 spaces). Backups p1rec/bak_prestige0/ (first run).
Idempotent. Run skill_tiers_fix.py afterwards (the caller), then format_check.py / check_class_abilities.py."""
import sys, os, shutil, struct, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
BK = '/home/claude/p1rec/bak_prestige0/'; os.makedirs(BK, exist_ok=True)
FILES = ('GameData/Skill.bin', 'GameData/Person.bin', 'GameData/Growth.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst')
for f in FILES:
    b = BK + f.replace('/', '_')
    if not os.path.exists(b): shutil.copy(R + f, b)
# ---- Skill
S = SK(G + 'Skill.bin')
assert S.F[62][0] == '回避' and S.F[47][0] == '外射程' and S.F[3][0] == '引数0' and S.F[8][0] == '種類' and S.F[12][0] == '習得優先'
assert S.get('SID_[e]瞬転[効果]', 62) in (50, 30); S.num('SID_[e]瞬転[効果]', 62, 30)
for k in ('SID_戦場の作劇', 'SID_戦場の作劇＋', 'SID_戦場の作劇＋＋'):
    assert S.get(k, 2) == 'MSID_H_StageProduction' and S.get(k, 47) in (5, 4); S.num(k, 47, 4)
assert S.get('SID_救世の光', 47) in (5, 4); S.num('SID_救世の光', 47, 4); S.strs('SID_救世の光', 3, ['4'])
DA, DAL = 'SID_神力の覚醒', 'SID_FW_神力の覚醒_習得'
if DAL not in S.rows: S.clone(DA, DAL)
S.num(DAL, 8, 1); S.num(DAL, 12, 0)
assert S.get(DAL, 0) == 'MSID_DivineAwakening' and S.get(DAL, 3) == ['+5'] and S.get(DAL, 76) == 5
S.save(G + 'Skill.bin')
# ---- Person
OLD, DISP = 'SID_[e]FW_Solel_herald', 'SID_[e]FW_disp_Solel'
P = SK(G + 'Person.bin'); PID = 'PID_ソレル'
f0 = P.get(PID, 13); assert f0[0] in ('SID_預言者の天冠',), f0
new = [s for s in f0 if s not in (DA, OLD, DISP)]
new = new[:1] + [OLD] + new[1:] + [DISP]       # personal skill near the front, display row at the end (as before)
P.strs(PID, 13, new); P.save(G + 'Person.bin')
# ---- Growth: LID_ソレル Lv 1 row -> DAL
K = IsFile(open(G + 'Growth.bin', 'rb').read()); RS = 72
name = lambda n: K.pstr(n) if not isinstance(n, str) else n
lo = next(lo for lo, n in K.labels if name(n) == 'LID_ソレル')
c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; b = K.target(lo + 0x20)[1]
hit = [i for i in range(c) if K.target(b + RS * i + 40)[1] in ('SID_FW_Solel_herald', DAL)]
assert len(hit) == 1 and K.data[b + RS * hit[0] + 0x20] == 1, hit
K.set_ptr(b + RS * hit[0] + 40, ('s', DAL)); open(G + 'Growth.bin', 'wb').write(K.encode())
# ---- text
C = zstandard.ZstdCompressor(level=19)
REP = {'USen': [('MSID_H_Flickering', 'Avo+50', 'Avo+30'), ('MSID_H_StageProduction', 'within 5 spaces', 'within 4 spaces')],
       'CNzh': [('MSID_H_Flickering', '回避+50', '回避+30'), ('MSID_H_StageProduction', '周围5格', '周围4格')]}
for lang, reps in REP.items():
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for lab, a, z in reps:
        i = M.labels[lab]; t = M.texts[i]
        if a.encode() in t: M.texts[i] = t.replace(a.encode(), z.encode())
        assert z.encode() in M.texts[i], (lang, lab)
    open(p, 'wb').write(C.compress(M.encode()))
# ---- checks
S2 = SK(G + 'Skill.bin'); P2 = SK(G + 'Person.bin')
assert S2.get('SID_[e]瞬転[効果]', 62) == 30 and S2.get('SID_戦場の作劇', 47) == 4 and S2.get('SID_救世の光', 3) == ['4']
assert DA not in P2.get(PID, 13) and OLD in P2.get(PID, 13) and DISP in P2.get(PID, 13)
print('prestige base: Maxim Avo 30, Dante 4, Eshmel 4, Solel', P2.get(PID, 13)[:3], '... learned', DAL)
