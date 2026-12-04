"""Owner 2026-12-04 (prestige review, design/prestige_abilities.md rows 81 / 85, and the owner's answers in
design/todo_local.md): base redesigns of two mod abilities, before their prestige versions (prestige_skills.py).
- Cirnesh, Killing Angle (learned, Lv 20 SID_FW_殺角 / Lv 35 SID_FW_殺角＋): was Crit+15 / +30 if foe attacks first.
  Now Crit+10 / +15 during combat (no attack-order condition, 立場 0), and effective against armored foes at
  Dex ÷ 2 %. The effectiveness is a co-learned (同時習得 119) copy of the game's armor-effective row SID_重装特効
  (timing 6, effect 2, needs the foe to have SID_重装, off against SID_重装特効無効 / SID_特効無効) with a Dex ÷ 2 roll
  (1017 < 1003, as the game's ÷ 2 triggers) and 必要スキル = either tier. Vanilla skills co-learn the flying version
  the same way (e.g. SID_攪乱射撃B -> SID_飛行特効). Owner's numbers: tiers +10 / +15 / +20.
- Ganshin, Furnace Heart (personal, Lv 1 SID_FW_炉心): was Atk+3, Hit+10 if attacking first. Now after each combat
  (timing 13, as Warrior's Clarity), at Mag ÷ 2 % (1017 < 1002), Def/Res ×1.5 until his next phase: helper
  SID_[e]FW_炉心[効果] = copy of Warrior's Clarity's effect row (timing 2, 周期 03, 寿命 1) with Avo 0, floats 守備 / 魔防
  1.5 (as Long Vigil) and 重複数 1 (so several combats in one phase don't multiply it).
Text: Skill.msbt USen / CNzh help of the three rows (labels used only by them; edited in place).
Backups p1rec/bak_prestige_base2/ (first run). Idempotent (list fields written only when they differ). Run before
prestige_skills.py (which clones these rows and runs skill_tiers_fix.py)."""
import sys, os, shutil, struct, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
BK = '/home/claude/p1rec/bak_prestige_base2/'; os.makedirs(BK, exist_ok=True)
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_')
    if not os.path.exists(b): shutil.copy(R + f, b)
S = SK(G + 'Skill.bin')
assert [S.F[j][0] for j in (19, 20, 23, 24, 25, 30, 49, 52, 53, 62, 63, 92, 93, 119, 120)] == \
    ['タイミング', '立場', '引数１', '比較', '引数２', '必要スキル', '重複数', '周期', '寿命', '回避', '必殺', '守備', '魔防', '同時習得スキル', '付与効果スキル']
def setl(k, j, v):   # list field, written only when it differs
    if (S.get(k, j) or []) != v: (S.nested if S.F[j][1].endswith('[,]') else S.strs)(k, j, v)
def flt(k, j, v): struct.pack_into('<f', S.K.data, S.o(k) + S.F[j][3], v)
# ---- Cirnesh
H = 'SID_[e]FW_殺角[特効]'
if H not in S.rows: S.clone('SID_重装特効', H)
S.num(H, 22, 3); S.num(H, 23, 1017); S.num(H, 24, 5); S.num(H, 25, 1003)
setl(H, 30, [['SID_FW_殺角'], ['SID_FW_殺角＋']])
for k, crit in (('SID_FW_殺角', 10), ('SID_FW_殺角＋', 15)):
    S.num(k, 20, 0); S.num(k, 63, crit); setl(k, 119, [H])
# ---- Ganshin
F = 'SID_[e]FW_炉心[効果]'
if F not in S.rows: S.clone('SID_[e]集中[効果]', F)
S.sptr(F, 0, S.get('SID_FW_炉心', 0)); S.sptr(F, 2, S.get('SID_FW_炉心', 2))
setl(F, 3, []); S.num(F, 62, 0); S.num(F, 49, 1); flt(F, 92, 1.5); flt(F, 93, 1.5)
k = 'SID_FW_炉心'
S.num(k, 19, 13); S.num(k, 20, 0); S.num(k, 18, 1)
S.num(k, 22, 3); S.num(k, 23, 1017); S.num(k, 24, 5); S.num(k, 25, 1002)
for j in (57, 58, 61): S.num(k, j, 0)
setl(k, 120, [F]); S.sptr(k, 141, 'Bmap_StatusUp')
S.save(G + 'Skill.bin')
# ---- text
TXT = {
 'MSID_H_FW_KillAngle': ('Grants Crit+10 during combat. Effective vs.\narmored. Trigger % = Dex ÷ 2.',
                         '战斗时，必杀+10。\n根据（技巧÷2）%几率发动，\n对重装有效。'),
 'MSID_H_FW_KillAngleP': ('Grants Crit+15 during combat. Effective vs.\narmored. Trigger % = Dex ÷ 2.',
                          '战斗时，必杀+15。\n根据（技巧÷2）%几率发动，\n对重装有效。'),
 'MSID_H_FW_Furnace': ("After combat, multiplies unit's Def/Res by 1.5\nuntil unit's next phase. Trigger % = Mag ÷ 2.",
                       '战斗后，根据（魔力÷2）%几率\n发动。防守·魔防变为1.5倍。\n（持续到自己的下一个行动阶段）'),
}
for lab, (en, cn) in TXT.items():
    for txt, lim in ((en, 55), (cn, 24)):
        ls = txt.split('\n'); assert len(ls) <= 3 and max(len(l) for l in ls) <= lim, (lab, txt)
    assert not any(c.isascii() and c.isalpha() for c in cn), lab
C = zstandard.ZstdCompressor(level=19)
for lang, i in (('USen', 0), ('CNzh', 1)):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for lab, t in TXT.items():
        assert lab in M.labels, lab; M.texts[M.labels[lab]] = t[i].encode() + b'\0'
    blob = C.compress(M.encode()); open(p, 'wb').write(blob)   # encode first: open() truncates
S2 = SK(G + 'Skill.bin')
for k in ('SID_FW_殺角', 'SID_FW_殺角＋', 'SID_FW_炉心', H, F):
    print(k, [(S2.F[j][0], S2.get(k, j)) for j in (19, 20, 23, 25, 30, 63, 119, 120)])
