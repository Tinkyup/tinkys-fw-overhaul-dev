"""Dietrich's exchange, one gift line: seven lists FW_Dietrich_<weekday>, each = the nine hidden-art scrolls + ONE
line 'Magic Echo Shards×100' priced at one gift he likes, a different one each weekday (Profile.bin PRF_ディートリヒ:
贈り物_好 = Kitten Figurine, Ebony Game Board, Box of Treats; 分類_好 = チェス, 動物, 甘味, 戦闘). Seven hub rows
ディートリヒ_FW店_<weekday> (曜日指定) open them with 'Firm'. FW_Dietrich itself is cut to Monday's ten rows (unused)."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
import msbtx
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
DAYS = ['月', '火', '水', '木', '金', '土', '日']
GIFTS = ['IID_子猫の置物', 'IID_黒檀の盤上遊戯', 'IID_甘いお菓子の小箱', 'IID_武術訓練用の重り', 'IID_サラミスの菓子', 'IID_盤上遊戯の定石集', 'IID_鬣飾り']
I = SK(P); N = [f[0] for f in I.F]
Pr = SK(G + 'GameData/Profile.bin'); PN = [f[0] for f in Pr.F]
fav = Pr.get('PRF_ディートリヒ（第三部）', PN.index('贈り物_好')) or Pr.get('PRF_ディートリヒ', PN.index('贈り物_好'))
like = set(Pr.get('PRF_ディートリヒ', PN.index('分類_好'))); bad = set(Pr.get('PRF_ディートリヒ', PN.index('分類_嫌')))
for g in GIFTS:
    c = set(I.get(g, 71) or []); assert I.get(g, 4) == 14 and I.get(g, 5) == 19 and (g in fav or c & like) and not c & bad, g
S = SK(G + 'GameData/Skill.bin'); SN = [f[0] for f in S.F]
SCR = []
for n in range(9):
    iid = 'IID_FW_Scroll_%02d' % n; a = I.get(iid, N.index('付与スキル'))[0]
    SCR.append((iid, S.get(a, [i for i, x in enumerate(SN) if x == '素材数'][1])))
assert [c for _, c in SCR] == [30, 30, 50, 50, 50, 50, 70, 70, 70]
B = 'IID_FW_EchoBundle'; assert I.get(B, N.index('変換数')) == 100
C = zstandard.ZstdCompressor(level=19)
for lang, name in (('USen', 'Magic Echo Shards×100'), ('CNzh', '魔响石×100')):
    fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn)
    M.texts[M.labels['MIID_FW_EchoBundle']] = (name + '\x00').encode(); open(fn, 'wb').write(C.compress(M.encode()))
def rows_for(d): return [dict(item=iid, ex=[('IID_魔響石', c)]) for iid, c in SCR] + [dict(item=B, ex=[(GIFTS[d], 1)])]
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
def fill(blob, rows):
    global gid
    for j, r in enumerate(rows):
        o = blob + RS * j; K.data[o:o + RS] = TB
        for rel, v in TP.items(): K.ptr[o + rel] = v
        gid += 1; struct.pack_into('<H', K.data, o + 0x10, j); struct.pack_into('<H', K.data, o + 0x16, gid)
        if j: K.ptr.pop(o + 32, None); struct.pack_into('<Q', K.data, o + 32, 0)
        K.set_ptr(o + 40, ('s', r['item']))
        K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
        struct.pack_into('<H', K.data, o + 104, 0); K.data[o + 106] = 0; K.data[o + 107] = 0; K.data[o + 108] = 0
def fill_ex(base_of, rows):
    for j, r in enumerate(rows):
        ex = r['ex']; arr = K.append(bytes(16 * len(ex)))
        for q, (m, c) in enumerate(ex): K.set_ptr(arr + 16 * q, ('s', m))
        cn = K.append(bytes([c for m, c in ex]) + bytes(8))
        o = base_of() + RS * j
        struct.pack_into('<HH', K.data, o + 72, len(ex), 16); K.set_ptr(o + 80, ('d', arr))
        struct.pack_into('<HH', K.data, o + 88, len(ex), 1); K.set_ptr(o + 96, ('d', cn))
for d, day in enumerate(DAYS):
    name = 'FW_Dietrich_' + day; rows = rows_for(d)
    if name in lab: continue
    a, cnt, first = state(); at = first + 48 * cnt
    K.insert(at, 48); a, cnt, first = state()
    K.data[at:at + 48] = HB
    for rel, v in HP.items(): K.ptr[at + rel] = v
    K.set_ptr(at + 8, ('s', name)); gid += 1
    struct.pack_into('<H', K.data, at + 0x10, cnt); struct.pack_into('<H', K.data, at + 0x12, len(rows)); struct.pack_into('<H', K.data, at + 0x16, gid)
    blob = K.append(bytes(RS * len(rows)))
    a, cnt, first = state(); at = first + 48 * cnt
    K.set_ptr(at + 0x20, ('d', blob)); fill(blob, rows)
    fill_ex(lambda: K.target(state()[2] + 48 * state()[1] + 0x20)[1], rows)
    a, cnt, first = state(); at = first + 48 * cnt
    K.labels.append([at, name]); K.labels.sort(key=lambda l: l[0]); struct.pack_into('<H', K.data, a + 0x12, cnt + 1); made += 1
# FW_Dietrich: Monday's rows
lab = {n: l for l, n in K.labels}; h = lab['FW_Dietrich']
if struct.unpack_from('<H', K.data, h + 0x12)[0] != 10:
    rows = rows_for(0); blob = K.append(bytes(RS * len(rows))); fill(blob, rows); fill_ex(lambda: blob, rows)
    struct.pack_into('<H', K.data, h + 0x12, len(rows)); K.set_ptr(h + 0x20, ('d', blob))
open(P, 'wb').write(K.encode())
print('lists made', made)
# --- hub rows
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル', '配置座標', 'y', 'z', '角度')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
G3 = 'キャラ_A30_3部'
def scripts(d): return [('曜日指定', [d]), ('加入中', ['ディートリヒ']), ('施設アクセス可拡張', ['Firm', 'FW_Dietrich_' + d]), ('施設開始拡張', ['月会話', 'Firm', 'FW_Dietrich_' + d])]
existing = {s(o + OFF['識別ラベル']) for o in rows_of(G3)}; n = 0
if 'ディートリヒ_FW店' in existing:
    o = [o for o in rows_of(G3) if s(o + OFF['識別ラベル']) == 'ディートリヒ_FW店'][0]
    assert get_scripts(o, sl) == [('加入中', ['ディートリヒ']), ('施設アクセス可拡張', ['Firm', 'FW_Dietrich']), ('施設開始拡張', ['月会話', 'Firm', 'FW_Dietrich'])], get_scripts(o, sl)
    F.set_ptr(o + OFF['識別ラベル'], ('s', 'ディートリヒ_FW店_月')); set_scripts(o, sl, scripts('月')); n += 1
for d in DAYS[1:]:
    labl = 'ディートリヒ_FW店_' + d
    if labl in {s(o + OFF['識別ラベル']) for o in rows_of(G3)}: continue
    a = [o for o in rows_of(G3) if s(o + OFF['識別ラベル']) == 'ディートリヒ_FW店_月'][0]
    o = append_row(G3, rs, a)
    F.set_ptr(o + OFF['識別ラベル'], ('s', labl)); set_scripts(o, sl, scripts(d)); n += 1
open(P, 'wb').write(F.encode())
print('hub rows', n)
