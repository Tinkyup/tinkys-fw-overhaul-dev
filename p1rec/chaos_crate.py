"""Da Mina Crate back to the game's own draw table (its six Da Mina items); the mod's 178-entry table (every piece of
gear, incl. lord / god weapons and enemy-only relics) moves to a new crate, 'Chaos Loot Crate' / 混沌战利品箱.
New draw table FW_カオス箱 = a copy of the 178 rows with fresh row ids; new item IID_FW_ChaosCrate = clone of the Da Mina
Crate pointing at it, 8000 G. Sold by Talimun (every list) and by Anna on Sunday, one in stock, restocked each chapter."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/p1rec')
import msbtx, loot
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
KEY = 'FW_カオス箱'; IID = 'IID_FW_ChaosCrate'; SRC = 'ダ・ミナの武具箱'
I = SK(P); N = [f[0] for f in I.F]
if IID not in I.rows:
    I.clone('IID_ダ・ミナの武具箱', IID)
    I.sptr(IID, 0, 'MIID_FW_ChaosCrate'); I.sptr(IID, 2, 'MIID_H_FW_ChaosCrate'); I.sptr(IID, N.index('抽選グループ'), KEY)
    I.num(IID, N.index('値段'), 8000); I.num(IID, N.index('売値'), 1600)
    I.save(P)
C = zstandard.ZstdCompressor(level=19)
TXT = {'USen': ('Chaos Loot Crate', 'Use to obtain one random weapon or piece\nof equipment. May hold gear found nowhere\nelse.'),
       'CNzh': ('混沌战利品箱', '打开后，\n随机获得1种武器或装备。\n可能开出别处没有的稀有品。')}
for lang, (name, hlp) in TXT.items():
    fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn); lim = (23, 48) if lang == 'USen' else (9, 17)
    assert len(name) <= lim[0] and all(len(x) <= lim[1] for x in hlp.split('\n')) and len(hlp.split('\n')) <= 3, (name, hlp)
    for labl, txt, lk in (('MIID_FW_ChaosCrate', name, 'MIID_DaminaBox'), ('MIID_H_FW_ChaosCrate', hlp, 'MIID_H_DaminaBox')):
        b = (txt + '\x00').encode()
        if labl in M.labels: M.texts[M.labels[labl]] = b
        else: M.add(labl, b, lk)
    open(fn, 'wb').write(C.compress(M.encode()))
K = IsFile(open(P, 'rb').read()); V = IsFile(open('/home/claude/gd/x/GameData/Item.bin', 'rb').read())
def desc(name):
    a = [t - 8 for t, (k, v) in K.ptr.items() if k == 's' and K.pstr(v) == name and K.ptr.get(t + 24, ('x',))[0] == 'd' and K.ptr.get(t + 32, ('x',))[0] == 'd']
    assert len(a) == 1, (name, a); a = a[0]; return a, struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 40)[1]
RS = 72
inst, t, rows = loot.load(K); m = {k: (a, tg, r) for k, a, tg, r in rows}
vi, vt, vrows = loot.load(V); vm = {k: r for k, a, tg, r in vrows}
a_d, n_d, f_d = desc('抽選'); assert n_d == inst['count'] and f_d == inst['rows'], (n_d, inst['count'])
if KEY not in m:
    ha, tg, r = m[SRC]; assert len(r) == 178 and [x[1] for x in r[:6]] == [x[1] for x in vm[SRC]]
    ids = [struct.unpack_from('<H', K.data, a + 0x16)[0] for k, a, tg2, rr in rows] + [struct.unpack_from('<H', K.data, o + 0x16)[0] for k, a, tg2, rr in rows for o, _ in rr]
    gid = max(ids)
    old = [(bytes(K.data[tg + RS * j:tg + RS * (j + 1)]), {q - (tg + RS * j): K.ptr[q] for q in K.ptr if tg + RS * j <= q < tg + RS * (j + 1)}) for j in range(178)]
    HB = bytes(K.data[ha:ha + 48]); HP = {q - ha: K.ptr[q] for q in K.ptr if ha <= q < ha + 48}
    # restore the Da Mina Crate: its first six rows are the game's own
    struct.pack_into('<H', K.data, ha + 0x12, 6)
    at = f_d + 48 * n_d
    K.insert(at, 48); a_d, n_d, f_d = desc('抽選'); assert at == f_d + 48 * n_d
    K.data[at:at + 48] = HB
    for rel, v in HP.items(): K.ptr[at + rel] = v
    K.set_ptr(at + 8, ('s', KEY)); gid += 1
    struct.pack_into('<H', K.data, at + 0x10, n_d); struct.pack_into('<H', K.data, at + 0x12, 178); struct.pack_into('<H', K.data, at + 0x16, gid)
    blob = K.append(bytes(RS * 178))
    a_d, n_d, f_d = desc('抽選'); at = f_d + 48 * n_d
    K.set_ptr(at + 0x20, ('d', blob))
    for j, (raw, ptrs) in enumerate(old):
        o = blob + RS * j; K.data[o:o + RS] = raw
        for rel, v in ptrs.items(): K.ptr[o + rel] = v
        gid += 1; struct.pack_into('<H', K.data, o + 0x10, j); struct.pack_into('<H', K.data, o + 0x16, gid)
    K.labels.append([at, KEY]); K.labels.sort(key=lambda l: l[0]); struct.pack_into('<H', K.data, a_d + 0x12, n_d + 1)
# --- shops: one more row at the end of a list
SR = 112
def shop_add(lname, item):
    lab = {n: l for l, n in K.labels}; h = lab[lname]; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
    if any(K.pstr(K.ptr[b + SR * j + 40][1]) == item for j in range(c)): return 0
    a, cnt, first = desc('店'); g = 0
    for r in range(cnt):
        hh = first + 48 * r; g = max(g, struct.unpack_from('<H', K.data, hh + 0x16)[0]); cc = struct.unpack_from('<H', K.data, hh + 0x12)[0]
        if (hh + 0x20) in K.ptr:
            bb = K.target(hh + 0x20)[1]
            for j in range(cc): g = max(g, struct.unpack_from('<H', K.data, bb + SR * j + 0x16)[0])
    old = [(bytes(K.data[b + SR * j:b + SR * (j + 1)]), {q - (b + SR * j): K.ptr[q] for q in K.ptr if b + SR * j <= q < b + SR * (j + 1)}) for j in range(c)]
    blob = K.append(bytes(SR * (c + 1)))
    for j, (raw, ptrs) in enumerate(old + [old[-1]]):
        o = blob + SR * j; K.data[o:o + SR] = raw
        for rel, v in ptrs.items(): K.ptr[o + rel] = v
    o = blob + SR * c
    struct.pack_into('<H', K.data, o + 0x10, c); struct.pack_into('<H', K.data, o + 0x16, g + 1)
    K.ptr.pop(o + 32, None); struct.pack_into('<Q', K.data, o + 32, 0)
    K.set_ptr(o + 40, ('s', item))
    K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
    for q in (80, 96): K.ptr.pop(o + q, None)
    K.data[o + 72:o + 104] = bytes(32)
    struct.pack_into('<H', K.data, o + 104, 0); K.data[o + 106] = 0; K.data[o + 107] = 1; K.data[o + 108] = 1
    lab = {n: l for l, n in K.labels}; h = lab[lname]
    struct.pack_into('<H', K.data, h + 0x12, c + 1); K.set_ptr(h + 0x20, ('d', blob)); return 1
n = sum(shop_add(l, IID) for l in ['FW_Talimun_' + d for d in '月火水木金土日'] + ['FW_Anna_日'])
open(P, 'wb').write(K.encode()); print('shop rows added', n)
