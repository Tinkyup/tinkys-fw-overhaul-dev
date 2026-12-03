"""Fortuna's exchange at the perch: seven lists FW_Fortuna_<weekday>, each ONE line 'Karma Shards×50' priced at one
gift she likes (Profile.bin PRF_フォトナ: 贈り物_好 = Exquisite Ring, Blue-Rose Bouquet, Eastern Tea Leaves; 分類_好 =
宝石 / 高級品 / 芸術 / 花 / 飲み物). Karma shards are a currency, not an item, so the line hands over a carrier item
IID_FW_KarmaBundle (kind 14, use 23, 変換数 50, no 変換先); the 'Echo Bundles' code patch turns a carrier without a
target item into 変換数 karma shards at purchase."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
import msbtx
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
DAYS = ['月', '火', '水', '木', '金', '土', '日']
GIFTS = ['IID_派手で美しい指輪', 'IID_蒼い薔薇の花束', 'IID_東方の最高級茶葉', 'IID_真紅の薔薇の花束', 'IID_モルフィスの紅茶', 'IID_小さい白い花の絵', 'IID_東方の耳飾り']
I = SK(P); N = [f[0] for f in I.F]
Pr = SK(G + 'GameData/Profile.bin'); PN = [f[0] for f in Pr.F]
fav = Pr.get('PRF_フォトナ', PN.index('贈り物_好')); like = set(Pr.get('PRF_フォトナ', PN.index('分類_好'))); bad = set(Pr.get('PRF_フォトナ', PN.index('分類_嫌')))
for g in GIFTS:
    c = set(I.get(g, 71) or []); assert I.get(g, 4) == 14 and I.get(g, 5) == 19 and (g in fav or c & like) and not c & bad, g
assert GIFTS[:3] == fav, fav
B = 'IID_FW_KarmaBundle'
if B not in I.rows: I.clone('IID_FW_EchoBundle', B)
I.sptr(B, 0, 'MIID_FW_KarmaBundle'); I.sptr(B, 2, 'MIID_H_FW_KarmaBundle'); I.strs(B, N.index('引数0'), ['50']); I.num(B, N.index('変換数'), 50)
I.save(P)
K = IsFile(open(P, 'rb').read()); lab = {n: l for l, n in K.labels}; o = lab[B]
if (o + 344) in K.ptr: K.ptr.pop(o + 344)
K.data[o + 344:o + 360] = bytes(16)
open(P, 'wb').write(K.encode()); I = SK(P)
assert I.get(B, N.index('変換先')) in (None, '', 0) and I.get(B, N.index('変換数')) == 50 and I.get(B, 4) == 14 and I.get(B, 5) == 23, (I.get(B, N.index('変換先')),)
assert I.get('IID_FW_EchoBundle', N.index('変換先')) == 'IID_魔響石'
C = zstandard.ZstdCompressor(level=19)
TXT = {'USen': ('Karma Shards×50', 'Becomes 50 karma shards when received.\nNeeds the Echo Bundles patch.'),
       'CNzh': ('因果碎片×50', '获得时变为50个因果碎片。\n需要安装“魔响礼包”代码补丁。')}
for lang, (name, hlp) in TXT.items():
    fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn)
    lim = (23, 48) if lang == 'USen' else (9, 17)
    assert len(name) <= lim[0] and all(len(x) <= lim[1] for x in hlp.split('\n')), (name, hlp)
    for labl, txt, lk in (('MIID_FW_KarmaBundle', name, 'MIID_FW_EchoBundle'), ('MIID_H_FW_KarmaBundle', hlp, 'MIID_H_FW_Scroll')):
        b = (txt + '\x00').encode()
        if labl in M.labels: M.texts[M.labels[labl]] = b
        else: M.add(labl, b, lk)
    open(fn, 'wb').write(C.compress(M.encode()))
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
HB = bytes(K.data[mk:mk + 48]); HP = {t - mk: K.ptr[t] for t in K.ptr if mk <= t < mk + 48}
gid = gmax(); made = 0
for d, dayn in enumerate(DAYS):
    name = 'FW_Fortuna_' + dayn
    if name in lab: continue
    a, cnt, first = state(); at = first + 48 * cnt
    K.insert(at, 48); a, cnt, first = state()
    K.data[at:at + 48] = HB
    for rel, v in HP.items(): K.ptr[at + rel] = v
    K.set_ptr(at + 8, ('s', name)); gid += 1
    struct.pack_into('<H', K.data, at + 0x10, cnt); struct.pack_into('<H', K.data, at + 0x12, 1); struct.pack_into('<H', K.data, at + 0x16, gid)
    blob = K.append(bytes(RS))
    a, cnt, first = state(); at = first + 48 * cnt
    K.set_ptr(at + 0x20, ('d', blob))
    o = blob; K.data[o:o + RS] = TB
    for rel, v in TP.items(): K.ptr[o + rel] = v
    gid += 1; struct.pack_into('<H', K.data, o + 0x10, 0); struct.pack_into('<H', K.data, o + 0x16, gid)
    K.set_ptr(o + 40, ('s', B))
    K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
    struct.pack_into('<H', K.data, o + 104, 0); K.data[o + 106] = 0; K.data[o + 107] = 0; K.data[o + 108] = 0
    arr = K.append(bytes(16)); K.set_ptr(arr, ('s', GIFTS[d])); cn = K.append(bytes([1]) + bytes(8))
    o = K.target(state()[2] + 48 * state()[1] + 0x20)[1]
    struct.pack_into('<HH', K.data, o + 72, 1, 16); K.set_ptr(o + 80, ('d', arr)); struct.pack_into('<HH', K.data, o + 88, 1, 1); K.set_ptr(o + 96, ('d', cn))
    a, cnt, first = state(); at = first + 48 * cnt
    K.labels.append([at, name]); K.labels.sort(key=lambda l: l[0]); struct.pack_into('<H', K.data, a + 0x12, cnt + 1); made += 1
open(P, 'wb').write(K.encode())
print('lists made', made)
