"""Owner 2026-12-02: Mars turns into his dragon form after a battle that leaves him under 1/3 HP; 3 turns; once per map;
his own stats. Data part (code: beckon_code.py part 3). Always from p1rec/bak_marsdragon/ copies.
- Job.bin JID_FW_マーズ竜: clone of JID_マーズ竜 (the story dragon class: monster, Nabataean dragon, ZOC ignore, large,
  Warrior's Eyes, size 2, move type 10, asset AID_マーズ竜) with every stat block (bases, growths, caps, the other
  blocks) copied from JID_ザ・ブレイド, so his stats stay what they are in his own class. Enemy-only lists and the
  difficulty link cleared. 専用装備 (class weapon, as the game's War Elephant class) = IID_FW_マーズ竜爪.
- Item.bin IID_FW_マーズ竜爪: clone of IID_マーズ竜_物攻 (Bringer's Claw: name, help, asset AID_マーズ竜_物攻), Mt 20,
  Hit 90 (the game's playable dragon attacks IID_竜化攻撃_*), weight 0, no rank, flags 53 (as the elephant's weapons).
- Variable.bin (end section, like FW_周回): FW_マーズ竜化 (turns left), FW_マーズ竜化済 (used on this map); also Beckoning's
  FW_誘引I (beckoned unit index) and FW_誘引T (turns left), used by beckon_code.py.
- AssetTable.bin (main + Timeskip option): row [JID_マーズ竜] (dragon model CD_527 + battle animations) and row
  [AID_マーズ, JID_マーズ竜] (Mars dragon look) get the extra alternative with JID_FW_マーズ竜. No rows added."""
import sys, os, struct, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell
from transplant import Merger
R = '/home/claude/out143/04007EF01F8AE000/'; G = R + 'Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_marsdragon/'
TS = R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'
FILES = {'Job.bin': G + 'Job.bin', 'Item.bin': G + 'Item.bin', 'Variable.bin': G + 'Variable.bin',
         'AssetTable.bin': G + 'AssetTable.bin', 'AssetTable_ts.bin': TS}
for n, p in FILES.items():
    if not os.path.exists(BK + n): shutil.copy(p, BK + n)
    shutil.copy(BK + n, p)
NJ, NI = 'JID_FW_マーズ竜', 'IID_FW_マーズ竜爪'
# ---- Job
J = SK(G + 'Job.bin'); jf = [f[0] for f in J.F]
J.clone('JID_マーズ竜', NJ)
STAT = {'HP', '力', '魔力', '技', '速さ', '幸運', '守備', '魔防', '魅力', '視界', '移動'}
idx = [i for i, f in enumerate(jf) if f in STAT]
for i in idx:
    ty = J.F[i][1]; v = J.get('JID_ザ・ブレイド', i)
    J.num(NJ, i, v if v is not None else 0)
for f in ('敵軍スキル', '敵軍猛撃スキル'): J.strs(NJ, jf.index(f), [])
dd = J.o(NJ) + J.F[jf.index('難易度差分')][3]; J.K.ptr.pop(dd, None); struct.pack_into('<Q', J.K.data, dd, 0)
J.strs(NJ, jf.index('専用装備'), [NI])
J.save(G + 'Job.bin')
# ---- Item
I = SK(G + 'Item.bin'); inf = [f[0] for f in I.F]
I.clone('IID_マーズ竜_物攻', NI)
for f, v in (('威力', 20), ('命中', 90), ('重さ', 0), ('特殊', 0)): I.num(NI, inf.index(f), v)
fl = [i for i, f in enumerate(inf) if f == 'フラグ'][0]; assert I.F[fl][1] == 'b32'
struct.pack_into('<I', I.K.data, I.o(NI) + I.F[fl][3], 53)
I.save(G + 'Item.bin')
# ---- Variable
K = IsFile(open(G + 'Variable.bin', 'rb').read())
for VAR in ('FW_マーズ竜化', 'FW_マーズ竜化済', 'FW_誘引I', 'FW_誘引T'):
    Sc = Schema(K); i = [x for x in Sc.inst if x['name'] == '変数'][0]; tt = Sc.types[i['type']]; Fd = tt['fields']
    rowsv = {cell(K, i['rows'] + tt['rs'] * r, Fd[0]): i['rows'] + tt['rs'] * r for r in range(i['count'])}
    assert VAR not in rowsv
    src = rowsv['FW_周回']; n = i['count']; end = i['rows'] + tt['rs'] * n
    K.insert(end, tt['rs']); mg = Merger(K, K); mg.copy_bytes(src if src < end else src + tt['rs'], end, tt['rs'])
    K.ptr.pop(end + Fd[0][3], None); K.set_ptr(end + Fd[0][3], ('s', VAR))
    ids = [struct.unpack_from('<H', K.data, i['rows'] + tt['rs'] * r + 0x16)[0] for r in range(n)]
    struct.pack_into('<H', K.data, end + 0x10, n); struct.pack_into('<H', K.data, end + 0x16, max(ids) + 1)
    Sc = Schema(K); i2 = [x for x in Sc.inst if x['name'] == '変数'][0]; struct.pack_into('<H', K.data, i2['at'] + 0x12, n + 1)
    fi = [f[0] for f in Fd].index('初期値'); struct.pack_into('<i', K.data, end + Fd[fi][3], 0)
    K = IsFile(K.encode())
open(G + 'Variable.bin', 'wb').write(K.encode())
# ---- AssetTable conditions (8-byte inner elements, as the game's)
def setcond(K, a, conds):
    no = K.append(bytes(16 * len(conds)))
    for m, cl in enumerate(conds):
        inner = K.append(bytes(8 * len(cl)))
        for q, t in enumerate(cl): K.set_ptr(inner + 8 * q, ('s', t))
        struct.pack_into('<HH', K.data, no + 16 * m, len(cl), 8); K.set_ptr(no + 16 * m + 8, ('d', inner))
    struct.pack_into('<HH', K.data, a, len(conds), 16); K.set_ptr(a + 8, ('d', no))
for P in (G + 'AssetTable.bin', TS):
    A = SK(P); n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; f0 = A.F[0]; done = []
    before = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(n)]
    for r in range(n):
        c = before[r][0]
        if c == [['JID_マーズ竜']]: setcond(A.K, b0 + rs * r + f0[3], c + [[NJ]]); done.append(r)
        elif c == [['AID_マーズ', 'JID_マーズ竜'], ['AID_マーズ', 'AID_マーズ竜'], ['PID_竜化_マーズ']]:
            setcond(A.K, b0 + rs * r + f0[3], c + [['AID_マーズ', NJ]]); done.append(r)
    assert len(done) == 2, (P, done)
    open(P, 'wb').write(A.K.encode())
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(n)]
    assert all(after[r] == before[r] for r in range(n) if r not in done)
    print(P[-45:], 'rows', done, [after[r][0] for r in done])
# ---- report
J = SK(G + 'Job.bin'); print(NJ, {jf[i]: J.get(NJ, i) for i in range(len(jf)) if J.get(NJ, i) not in (None, 0, [], '')})
I = SK(G + 'Item.bin'); print(NI, {inf[i]: I.get(NI, i) for i in range(len(inf)) if I.get(NI, i) not in (None, 0, [], '')})
