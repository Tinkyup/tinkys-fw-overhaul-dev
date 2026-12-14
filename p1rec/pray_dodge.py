"""Owner 2026-12-14 (on Pray = area heal of pray_heal.py): "add the dodge *2 back" (asked just before: "i thought it affects
dodge and res too?"). Read: Ddg x2 only, on top of the heal; Rsl stays as it is.
SID_FW_祈り 付与効果スキル [] -> [SID_[e]FW_祈り[効果]]: the status of pray.py (周期 06 寿命 1: lasts through the ally's next combat)
given by the command to the allies it heals (assumed: an area command's 付与効果スキル reaches each target, as its heal does; to be
checked in game). SID_[e]FW_祈り[効果] 魔防 x2 -> x1 (1.0, f32 0x3F800000); 必避 x2 kept.
Text (USen, CNzh; EUen = USen at packing): command help and status help.
Backup bak_praydodge/ (first run). In place, idempotent; Skill.bin diff against the backup = those two rows, the cells named.
ORDER: after pray.py and pray_heal.py."""
import sys, os, shutil, struct, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_praydodge/'
FILES = ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst')
os.makedirs(BK, exist_ok=True)
for f in FILES:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
A, E = 'SID_FW_祈り', 'SID_[e]FW_祈り[効果]'
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
GF, MD, DG = 120, 69, 73   # the float multiplier columns (魔防 / 必避 also name s16 / other float columns)
assert sf[GF] == '付与効果スキル' and S.F[MD][:2] == ('魔防', 'float') and S.F[DG][:2] == ('必避', 'float')
assert S.get(E, MD) in (0x40000000, 0x3F800000)
assert S.get(A, sf.index('効果')) == 10 and S.get(E, DG) == 0x40000000, (S.get(A, sf.index('効果')), S.get(E, DG))
if S.get(A, GF) != [E]: S.strs(A, GF, [E])
if S.get(E, MD) != 0x3F800000: struct.pack_into('<I', S.K.data, S.o(E) + S.F[MD][3], 0x3F800000)
S.save(G + 'Skill.bin')
T = {'MSID_H_FW_Pray': ('Restores 30 HP to allies within 2 spaces and doubles\ntheir Ddg through their next combat.',
                        '周围2格内的我方HP回复30，\n必避变为2倍。\n（战斗1次后复原）'),
     'MSID_H_R_FW_Pray': ('Multiplies Ddg by 2 through next combat.', '必避变为2倍。\n（战斗1次后复原）')}
for en, cn in T.values():
    for t, n in ((en, 55), (cn, 24)): assert len(t.split('\n')) <= 3 and max(map(len, t.split('\n'))) <= n, t
    assert not any(c.isascii() and c.isalpha() for c in cn.replace('HP', '')), cn
C = zstandard.ZstdCompressor(level=19)
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); ch = False
    for l, v in T.items():
        x = v[n].encode() + b'\0'; assert l in M.labels, l
        if M.texts[M.labels[l]] != x: M.texts[M.labels[l]] = x; ch = True
    if ch: open(p, 'wb').write(C.compress(M.encode()))
B = SK(BK + 'GameData_Skill.bin'); S = SK(G + 'Skill.bin')
assert set(S.rows) == set(B.rows)
diff = sorted((r, i) for r in S.rows for i in range(len(S.F)) if S.get(r, i) != B.get(r, i))
assert set(diff) <= {(A, GF), (E, MD)}, diff
print('pray dodge:', S.get(A, GF), 'Rsl', hex(S.get(E, MD)), 'Ddg', hex(S.get(E, DG)), 'diff', diff)
