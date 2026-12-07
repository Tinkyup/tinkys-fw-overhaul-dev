"""Owner 2026-12-07 ("give him bulwark stance - incoming damage reduced to 20%", "redirected damage - 50%", "approve last").
New combat art SID_FW_城壁の構え (clone of Defense Stance: infantry only, used on himself, no limit) -> status
SID_[e]FW_城壁の構え[効果] until his next phase (clone of Dew of Protection: timing 17, effect 25; value 20, 有効行動 as Guardian's
Duty, marker 配置確率 0xF4: duty_redirect_code.py halves his redirected damage while he has it).
Growth.bin: extra row in LID_バッカニア at armor rank 11, right after SID_守備の大防御 (Defense Fend).
Text USen / CNzh. Backups bak_bulwark/ (first run). Idempotent. Runs skill_tiers_fix.py and check_class_abilities.py."""
import sys, os, struct, shutil, subprocess, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_bulwark/'; os.makedirs(BK, exist_ok=True)
for f in ('GameData/Skill.bin', 'GameData/Growth.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
A, E, LID, ANC = 'SID_FW_城壁の構え', 'SID_[e]FW_城壁の構え[効果]', 'LID_バッカニア', 'SID_守備の大防御'
T = {'MSID_FW_BulwarkStance': ('MSID_Guard', 'Bulwark Stance', '壁垒架势'),
     'MSID_H_FW_BulwarkStance': ('MSID_H_FW_P_Duty', "[Infantry] Until unit's next phase, reduces damage\nto 20% when attacked and halves damage taken for\nallies with Prestige Duty.",
                                 '【步兵】受到的伤害减少至20%，\n代替我方承受的伤害减半。\n（持续到自己的下一个行动阶段）'),
     'MSID_H_R_FW_BulwarkStance': ('MSID_H_FW_P_Duty', 'Reduces damage to 20% when attacked. Halves\ndamage taken for allies with Prestige Duty.', '受到的伤害减少至20%，\n代替我方承受的伤害减半。')}
for _, en, cn in T.values():
    for t, n in ((en, 55), (cn, 24)): assert len(t.split('\n')) <= 3 and max(map(len, t.split('\n'))) <= n, t
    assert not any(c.isascii() and c.isalpha() for c in cn), cn
S = SK(G + 'Skill.bin')
if A not in S.rows: S.clone('SID_守備の構え', A)
if E not in S.rows: S.clone('SID_加護の露効果', E)
def st(k, j, v):
    if S.get(k, j) != v: S.sptr(k, j, v)
def ls(k, j, v):
    if (S.get(k, j) or []) != v: S.strs(k, j, v)
st(A, 0, 'MSID_FW_BulwarkStance'); st(A, 2, 'MSID_H_FW_BulwarkStance'); ls(A, 3, []); ls(A, 120, [E]); st(A, 154, 'IconCombatArts_Special')   # new SID: empty = no icon
st(E, 0, 'MSID_FW_BulwarkStance'); st(E, 2, 'MSID_H_R_FW_BulwarkStance'); ls(E, 3, []); st(E, 154, 'IconCombatArts_Special')
if S.get(E, 39) != ['1400']: S.val(E, 20)
S.num(E, 37, S.get('SID_守護騎士の務め', 37)); S.num(E, 130, 0xF4)
assert [k for k in S.rows if k and S.get(k, 130) == 0xF4] == [E]
S.save(G + 'Skill.bin')
K = IsFile(open(G + 'Growth.bin', 'rb').read()); RS = 72
def labs(): return {(K.pstr(n) if not isinstance(n, str) else n): lo for lo, n in K.labels}
def rows(l):
    a = labs()[l]; return a, struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 0x20)[1]
a, c, b = rows(LID); sk = [K.target(b + RS * i + 40)[1] for i in range(c)]
if A not in sk:
    ids = []
    for l in labs():
        if l.startswith('LID_'):
            x, n, y = rows(l); ids += [struct.unpack_from('<H', K.data, x + 0x16)[0]] + [struct.unpack_from('<H', K.data, y + RS * i + 0x16)[0] for i in range(n)]
    o = b + RS * sk.index(ANC); assert bytes(K.data[o + 0x20:o + 0x23]) == bytes([0, 10, 11]) and {t - o for t in K.ptr if o <= t < o + RS} == {8, 40}
    row = bytes(K.data[o:o + RS]); at = o + RS; K.insert(at, RS); K.data[at:at + RS] = row
    K.set_ptr(at + 8, ('s', LID)); K.set_ptr(at + 40, ('s', A)); struct.pack_into('<H', K.data, at + 0x16, max(ids) + 1)
    a, c, b = rows(LID); struct.pack_into('<H', K.data, a + 0x12, c + 1)
    for i in range(c + 1): struct.pack_into('<H', K.data, b + RS * i + 0x10, i)
    open(G + 'Growth.bin', 'wb').write(K.encode())
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, v in T.items():
        x = v[1 + n].encode() + b'\0'
        if l in M.labels: M.texts[M.labels[l]] = x
        else: M.add(l, x, v[0])
    blob = zstandard.ZstdCompressor(level=19).compress(M.encode()); open(p, 'wb').write(blob)
for s in (['skill_tiers_fix.py'], ['check_class_abilities.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + s[0]] + s[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    print(r.stdout.strip()[-420:])
