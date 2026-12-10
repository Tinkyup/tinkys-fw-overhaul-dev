"""Owner 2026-12-10 (2.0.0 path commands, Sword path): Riposte Stance, a top-level battle command for Myrmidon, Shido,
Swordmaster and The Blade ("make it once per turn - avo crit +30 to +10; incoming damage halved", "no combat scene needed",
guard pose "it looks good to me", "In the menu call it riposte", "It needs to be the top level", "build it").
Rows (Skill.bin):
  SID_FW_リポストの構え          command: clone of SID_FW_城壁の構え (Bulwark Stance = Defense Stance clone), used on self,
                                 no 必要スキル (the class list decides who has it), コマンド名 MID_BtlMenu_Skill_Riposte,
                                 BMAPモーション GuardStart (AnimSet column; sword set AB_998 has its own clip), effect flash kept.
  SID_[e]FW_リポストの構え[効果]  clone of SID_[e]FW_城壁の構え[効果] (Dew of Protection: timing 17, effect 25) with value 50
                                 (damage taken x50%) and 配置確率 0 (no Prestige Duty marker).
  SID_[e]FW_リポストの構え[能力]  clone of SID_[e]守備の構え[効果] (timing 2, until the unit's next phase): 回避 +10, 必殺 +10,
                                 守備 0, no 引数0.
Top level: the game's DirectSkillMenuItem (main.mem 0x1A2D520 -> 0x856020 mask 4 -> 0x1A334E0) gives each 種類 2 skill
in the unit's +0x5B0 list its own entry labelled with コマンド名; the class 所持スキル feeds that list (0x856AA0) without
the learned-skill kind filter 0x278. Not tested in game.
Job.bin 所持スキル: SID_FW_リポストの構え after the class's last named ability on JID_剣士, JID_シドー, JID_ソードマスター,
JID_ザ・ブレイド. Text: Skill.msbt (name, help, status help) and System_Bmap.msbt (menu label; the mod did not ship this
file before: copied from msg_in, checked byte-identical to the update's USen / CNzh / EUen files 2026-12-10).
Backups bak_riposte/ (first run). In place and idempotent (run again after scripts that rebuild Skill.bin / Job.bin from
older backups: class_paths.py, prestige_*.py). Runs skill_tiers_fix.py and check_class_abilities.py."""
import sys, os, shutil, subprocess, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_riposte/'
MSG_IN = '/home/claude/msg_in/usen/'
os.makedirs(BK, exist_ok=True)
for lang in ('USen', 'CNzh'):   # menu text file: start from the game's own copy
    p = R + 'Msg/%s/System_Bmap.msbt.zst' % lang
    if not os.path.exists(p): shutil.copy(MSG_IN + '%s/System_Bmap.msbt.zst' % lang, p)
FILES = ('GameData/Skill.bin', 'GameData/Job.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst',
         'Msg/USen/System_Bmap.msbt.zst', 'Msg/CNzh/System_Bmap.msbt.zst')
for f in FILES:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
A, E1, E2 = 'SID_FW_リポストの構え', 'SID_[e]FW_リポストの構え[効果]', 'SID_[e]FW_リポストの構え[能力]'
JOBS = ['JID_剣士', 'JID_シドー', 'JID_ソードマスター', 'JID_ザ・ブレイド']
CMD = 'MID_BtlMenu_Skill_Riposte'
T = {'MSID_FW_RiposteStance': ('MSID_Guard', 'Riposte Stance', '反击架势'),
     'MSID_H_FW_RiposteStance': ('MSID_H_Guard', "Until unit's next phase, halves damage taken\nand grants Avo +10 and Crit +10.",
                                 '受到的伤害减半，回避+10，必杀+10。\n（持续到自己的下一个行动阶段）'),
     'MSID_H_R_FW_RiposteStance': ('MSID_H_R_Def_Avo', 'Halves damage taken. Grants Avo +10 and Crit +10.', '受到的伤害减半，回避+10，必杀+10。')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Riposte', '反击')}
for _, en, cn in list(T.values()) + list(MENU.values()):
    for t, n in ((en, 55), (cn, 24)): assert len(t.split('\n')) <= 3 and max(map(len, t.split('\n'))) <= n, t
    assert not any(c.isascii() and c.isalpha() for c in cn), cn
# ---- Skill.bin
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
assert (sf[5], sf[30], sf[39], sf[62], sf[63], sf[81], sf[120], sf[130], sf[148]) == \
    ('コマンド名', '必要スキル', '値', '回避', '必殺', '守備', '付与効果スキル', '配置確率', 'BMAPモーション')
if A not in S.rows: S.clone('SID_FW_城壁の構え', A)
if E1 not in S.rows: S.clone('SID_[e]FW_城壁の構え[効果]', E1)
if E2 not in S.rows: S.clone('SID_[e]守備の構え[効果]', E2)
def st(k, j, v):
    if S.get(k, j) != v: S.sptr(k, j, v)
def ls(k, j, v):
    if (S.get(k, j) or []) != v: S.strs(k, j, v)
def nm(k, j, v):
    if S.get(k, j) != v: S.num(k, j, v)
st(A, 0, 'MSID_FW_RiposteStance'); st(A, 2, 'MSID_H_FW_RiposteStance'); st(A, 5, CMD); st(A, 148, 'GuardStart')
if S.get(A, 30): S.nested(A, 30, [])
ls(A, 120, [E1, E2]); st(A, 154, 'IconCombatArts_Special')
st(E1, 0, 'MSID_FW_RiposteStance'); st(E1, 2, 'MSID_H_R_FW_RiposteStance'); nm(E1, 130, 0)
if S.get(E1, 39) != ['3200']: S.val(E1, 50)
assert S.get(E1, 39) == ['3200'], S.get(E1, 39)   # value is stored as s16 50 -> '3200' (hex dump of the bytes)
st(E2, 0, 'MSID_FW_RiposteStance'); st(E2, 2, 'MSID_H_R_FW_RiposteStance'); ls(E2, 3, [])
nm(E2, 62, 10); nm(E2, 63, 10); nm(E2, 81, 0)
S.save(G + 'Skill.bin')
# ---- Job.bin
J = SK(G + 'Job.bin'); assert J.F[14][0] == '所持スキル'
named = lambda s: s in S.rows and S.get(s, 0) and not s.startswith('SID_[e]')
for j in JOBS:
    own = list(J.get(j, 14) or [])
    if A in own: continue
    last = max(i for i, s in enumerate(own) if named(s)); own.insert(last + 1, A); J.strs(j, 14, own)
J.save(G + 'Job.bin')
# ---- text
C = zstandard.ZstdCompressor(level=19)
for fn, rows in (('Skill', T), ('System_Bmap', MENU)):
    for n, lang in enumerate(('USen', 'CNzh')):
        p = R + 'Msg/%s/%s.msbt.zst' % (lang, fn); M, _ = msbtx.load(p)
        for l, v in rows.items():
            x = v[1 + n].encode() + b'\0'
            if l in M.labels: M.texts[M.labels[l]] = x
            else: M.add(l, x, v[0])
        open(p, 'wb').write(C.compress(M.encode()))
for s in (['skill_tiers_fix.py'], ['check_class_abilities.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + s[0]] + s[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    print(r.stdout.strip()[-420:])
# ---- checks against the backups: only the planned rows changed
B, N = SK(BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
diff = [k for k in N.rows if k not in B.rows or row(N, k) != row(B, k)]
assert set(diff) <= {A, E1, E2}, diff
print('Skill rows new / changed vs backup:', diff)
BJ, NJ = SK(BK + 'GameData_Job.bin'), SK(G + 'Job.bin')
jd = [k for k in NJ.rows if [NJ.get(k, i) for i in range(len(NJ.F))] != [BJ.get(k, i) for i in range(len(BJ.F))]]
assert set(jd) <= set(JOBS), jd
print('Job rows changed:', jd)
