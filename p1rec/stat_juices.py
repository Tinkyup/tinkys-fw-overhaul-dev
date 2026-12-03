"""Ten new juices at the Dagsion drinks stand that do what the permanent stat boosters do.
Each is a clone of its booster (same use type / target / amount / help text) with a juice name, a juice icon and juice price,
sold for ingredients: fruit + Wonder Leaves, stock 1, +1 per chapter."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/p1rec')
import msbtx, shops
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
SHOP = '帝都ダグシオン_飲み物係'; WONDER = 'IID_ワンダーリーフ'
#  key, booster, EN, CN, fruit, fruit count, wonder count, icon from this juice
J = [('HP',  'IID_天使の衣',   'Vitality Juice',  '生命果汁', 'IID_ギンジ', 5, 3, 'IID_ギンジ―エール'),
     ('Str', 'IID_力のしずく', 'Strength Juice',  '力量果汁', 'IID_パイヤ', 5, 3, 'IID_メララーエール'),
     ('Mag', 'IID_精霊の粉',   'Magic Juice',     '魔力果汁', 'IID_バク', 5, 3, 'IID_ソルギーエール'),
     ('Dex', 'IID_秘伝の書',   'Dexterity Juice', '技巧果汁', 'IID_リナリア', 5, 3, 'IID_リナリーエール'),
     ('Spd', 'IID_はやての羽', 'Speed Juice',     '速度果汁', 'IID_デーツ', 5, 3, 'IID_チャノキエール'),
     ('Lck', 'IID_女神の像',   'Luck Juice',      '幸运果汁', 'IID_イチノミ', 5, 3, 'IID_オブローエール'),
     ('Def', 'IID_大亀の甲羅', 'Defense Juice',   '防守果汁', 'IID_ミラニラ', 5, 3, 'IID_オリバーエール'),
     ('Res', 'IID_魔除け',     'Resistance Juice','魔防果汁', 'IID_スウィートリーフ', 5, 3, 'IID_キンバーエール'),
     ('Cha', 'IID_黒真珠',     'Charm Juice',     '魅力果汁', 'IID_ポンゴ', 5, 3, 'IID_ポンゴーエール'),
     ('Mov', 'IID_風呼びの靴', 'Swiftfoot Juice', '疾行果汁', 'IID_ザンゲ', 8, 5, 'IID_ザンギーエール')]
I = SK(P); N = [f[0] for f in I.F]
for k, src, en, cn, fr, nf, nw, ic in J:
    for x in (src, fr, ic, WONDER): assert x in I.rows, x
    iid = 'IID_FW_Juice_' + k
    if iid not in I.rows: I.clone(src, iid)
    I.sptr(iid, 0, 'MIID_FW_Juice_' + k)
    I.sptr(iid, N.index('アイコン名'), I.get(ic, N.index('アイコン名')))
    I.num(iid, N.index('値段'), I.get(ic, N.index('値段'))); I.num(iid, N.index('売値'), I.get(ic, N.index('売値')))
LIKE = I.get('IID_ギンジ―エール', 0)
I.save(P)
# shop rows
K = IsFile(open(P, 'rb').read())
def hdr():
    for lo, n in K.labels:
        if n == SHOP: return lo
def grp():
    lo = hdr(); return lo, struct.unpack_from('<H', K.data, lo + 0x12)[0], K.target(lo + 0x20)[1]
RS = 112
def have():
    lo, c, b = grp(); return {K.pstr(K.ptr[b + RS * i + 40][1]) if hasattr(K, 'pstr') else None for i in range(c)}
def append_row(tmpl_index):
    lo, c, b = grp(); tmpl = b + RS * tmpl_index
    tb = bytes(K.data[tmpl:tmpl + RS]); tp = {t - tmpl: K.ptr[t] for t in K.ptr if tmpl <= t < tmpl + RS}
    end = b + RS * c; K.insert(end, RS); lo, c, b = grp()
    K.data[end:end + RS] = tb
    for rel, v in tp.items(): K.ptr[end + rel] = v
    gid = max(struct.unpack_from('<H', K.data, b + RS * k + 0x16)[0] for k in range(c))
    struct.pack_into('<H', K.data, end + 0x10, c); struct.pack_into('<H', K.data, end + 0x16, gid + 1)
    struct.pack_into('<H', K.data, lo + 0x12, c + 1)
    return end
K0, F0, S0 = shops.load(P)
existing = {str(r[1]) for nm, o, tg, rows in S0 if nm == SHOP for a, r in rows}
added = 0
for k, src, en, cn, fr, nf, nw, ic in J:
    iid = 'IID_FW_Juice_' + k
    if iid in existing: continue
    o = append_row(1)                      # template: Ginji Juice (no condition, one ingredient)
    K.set_ptr(o + 40, ('s', iid))
    arr = K.append(bytes(16 * 2)); K.set_ptr(arr, ('s', fr)); K.set_ptr(arr + 16, ('s', WONDER))
    lo, c, b = grp(); o = b + RS * (c - 1)
    struct.pack_into('<HH', K.data, o + 72, 2, 16); K.set_ptr(o + 80, ('d', arr))
    cnt = K.append(bytes([nf, nw]) + bytes(6))
    lo, c, b = grp(); o = b + RS * (c - 1)
    struct.pack_into('<HH', K.data, o + 88, 2, 1); K.set_ptr(o + 96, ('d', cnt))
    K.data[o + 107] = 1; K.data[o + 108] = 1
    added += 1
open(P, 'wb').write(K.encode())
# names
C = zstandard.ZstdCompressor(level=19)
for lang, li in (('USen', 2), ('CNzh', 3)):
    fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn)
    for row in J:
        lab = 'MIID_FW_Juice_' + row[0]; b = (row[li] + '\x00').encode()
        if lab in M.labels: M.texts[M.labels[lab]] = b
        else: M.add(lab, b, LIKE)
    open(fn, 'wb').write(C.compress(M.encode()))
print('items', len(J), 'shop rows added', added, 'name label like', LIKE)
