"""Dietrich's exchange (same scheme as Tialla's): list FW_Dietrich opened with the 'Firm' exchange menu.
 - 9 new items IID_FW_Scroll_NN, clones of Archive B (use 16) with 付与スキル = one of the game's nine Hidden combat
   arts (SID_秘伝・*). Price = the art's own 伝授素材 cost in Magic Echo Shards (30 / 50 / 70). Each row carries the
   art's own 必要フラグ (使用許可_秘伝・*) as its sale condition: Dietrich only sells a secret he has learned.
 - 1 new item IID_FW_EchoBundle, clone of the Part 3 Magic Echo Rock (変換先 Magic Echo Shard) with 変換数 100.
   One row per gift item (use 19): 1 gift -> 1 bundle. Turning the bundle into 100 shards on purchase needs the code
   patch 'Echo Bundles' (shops put items in the bag without the game's rock-to-shard conversion).
 - The old gold rows (shard + four stones) are no longer referenced."""
import sys, struct, zstandard, re
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
import msbtx
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
I = SK(P); N = [f[0] for f in I.F]
S = SK(G + 'GameData/Skill.bin'); SN = [f[0] for f in S.F]
ARTS = [k for k in S.rows if k.startswith('SID_秘伝・') and not k.endswith(('＋', '[敵]'))]
assert len(ARTS) == 9, ARTS
FLAG = {}; COST = {}
for a in ARTS:
    fl = S.get(a, SN.index('必要フラグ')); assert fl and len(fl) == 1 and fl[0].startswith('使用許可_'), (a, fl)
    COST[a] = S.get(a, [i for i, n in enumerate(SN) if n == '素材数'][1])
    assert S.get(a, SN.index('伝授素材')) == 'IID_魔響石' and COST[a] in (30, 50, 70), a
    FLAG[a] = fl[0]
SHARD = 'IID_魔響石'; ROCK = 'IID_魔響石・大_第3部'
assert I.get(ROCK, N.index('変換先')) == SHARD and I.get(ROCK, N.index('変換数')) == 30
SCR = []
for n, a in enumerate(ARTS):
    iid = 'IID_FW_Scroll_%02d' % n
    if iid not in I.rows: I.clone('IID_アーカイヴβ', iid)
    I.sptr(iid, 0, 'MIID_FW_Scroll_%02d' % n); I.sptr(iid, 2, 'MIID_H_FW_Scroll'); I.strs(iid, N.index('付与スキル'), [a])
    SCR.append((iid, a))
B = 'IID_FW_EchoBundle'
if B not in I.rows: I.clone(ROCK, B)
I.sptr(B, 0, 'MIID_FW_EchoBundle'); I.strs(B, N.index('引数0'), ['100']); I.num(B, N.index('変換数'), 100)
I.save(P); I = SK(P)
assert I.get(B, N.index('変換数')) == 100 and I.get(B, N.index('変換先')) == SHARD and I.get(B, 2) == I.get(ROCK, 2)
GIFT = [k for k in I.rows if I.get(k, 4) == 14 and I.get(k, 5) == 19]
C = zstandard.ZstdCompressor(level=19)
TXT = {'USen': ('Use to learn this hidden combat art.\nNeeds the Authority Manuals patch.', 'Magic Echo Boulder'),
       'CNzh': ('使用后习得这项秘传战技。\n需要安装“指挥教本”代码补丁。', '魔响石·巨大')}
for lang, (hlp, bname) in TXT.items():
    SM, _ = msbtx.load(G + f'Msg/{lang}/Skill.msbt.zst')
    fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn)
    like = I.get('IID_アーカイヴβ', 0); likeh = I.get('IID_アーカイヴβ', 2)
    def put(lab, txt, lk):
        b = (txt + '\x00').encode()
        if lab in M.labels: M.texts[M.labels[lab]] = b
        else: M.add(lab, b, lk)
    assert M.texts[M.labels['MIID_H_FW_Manual']].decode().count('\n') == 1
    put('MIID_H_FW_Scroll', hlp, likeh); put('MIID_FW_EchoBundle', bname, I.get(ROCK, 0))
    for n, (iid, a) in enumerate(SCR):
        t = SM.texts[SM.labels[S.get(a, 0)]].split(b'\x0e')[0].decode('utf8').rstrip('\x00'); assert t and len(t) <= (23 if lang == 'USen' else 9), t
        put('MIID_FW_Scroll_%02d' % n, t, like)
    open(fn, 'wb').write(C.compress(M.encode()))
# --- shop list
ROWS = [dict(item=iid, cond=[], ex=[(SHARD, COST[a])]) for iid, a in SCR] + [dict(item=B, cond=[], ex=[(g, 1)]) for g in GIFT]
K = IsFile(open(P, 'rb').read()); RS = 112
def state():
    a = [t - 8 for t, (k, v) in K.ptr.items() if k == 's' and K.pstr(v) == '店' and K.ptr.get(t + 24, ('x',))[0] == 'd' and K.ptr.get(t + 32, ('x',))[0] == 'd'][0]
    return a, struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 40)[1]
def gmax():
    a, cnt, first = state(); m = 0
    for r in range(cnt):
        h = first + 48 * r; m = max(m, struct.unpack_from('<H', K.data, h + 0x16)[0]); c = struct.unpack_from('<H', K.data, h + 0x12)[0]
        if (h + 0x20) in K.ptr:
            b = K.target(h + 0x20)[1]
            for j in range(c): m = max(m, struct.unpack_from('<H', K.data, b + RS * j + 0x16)[0])
    return m
lab = {n: l for l, n in K.labels}
mk = lab['帝都ダグシオン_市場']; tb0 = K.target(mk + 0x20)[1]
TB = bytes(K.data[tb0:tb0 + RS]); TP = {t - tb0: K.ptr[t] for t in K.ptr if tb0 <= t < tb0 + RS}
h = lab['FW_Dietrich']; old = struct.unpack_from('<H', K.data, h + 0x12)[0]
if old == len(ROWS): print('already built'); sys.exit()
assert old == 5, old
gid = gmax()
blob = K.append(bytes(RS * len(ROWS)))        # appended at the end: no offsets before it move
for j, r in enumerate(ROWS):
    o = blob + RS * j; K.data[o:o + RS] = TB
    for rel, v in TP.items(): K.ptr[o + rel] = v
    gid += 1; struct.pack_into('<H', K.data, o + 0x10, j); struct.pack_into('<H', K.data, o + 0x16, gid)
    if j: K.ptr.pop(o + 32, None); struct.pack_into('<Q', K.data, o + 32, 0)
    K.set_ptr(o + 40, ('s', r['item']))
    K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
    struct.pack_into('<H', K.data, o + 104, 0); K.data[o + 106] = 0; K.data[o + 107] = 0; K.data[o + 108] = 0
for j, r in enumerate(ROWS):
    o = blob + RS * j
    if r['cond']:
        ca = K.append(bytes(8 * len(r['cond'])))
        for q, c in enumerate(r['cond']): K.set_ptr(ca + 8 * q, ('s', c))
        struct.pack_into('<HH', K.data, o + 56, len(r['cond']), 8); K.set_ptr(o + 64, ('d', ca))
    ex = r['ex']; arr = K.append(bytes(16 * len(ex)))
    for q, (m, c) in enumerate(ex): K.set_ptr(arr + 16 * q, ('s', m))
    cn = K.append(bytes([c for m, c in ex]) + bytes(8))
    struct.pack_into('<HH', K.data, o + 72, len(ex), 16); K.set_ptr(o + 80, ('d', arr))
    struct.pack_into('<HH', K.data, o + 88, len(ex), 1); K.set_ptr(o + 96, ('d', cn))
struct.pack_into('<H', K.data, h + 0x12, len(ROWS)); K.set_ptr(h + 0x20, ('d', blob))
open(P, 'wb').write(K.encode())
print('scrolls', len(SCR), 'gifts', len(GIFT), 'rows', len(ROWS))
