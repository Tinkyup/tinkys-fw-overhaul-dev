"""Theodora's battalion contracts (Part 3): one item per battalion (99, clones of a mount deed with the mount key cleared;
Legion.bin row number in the item's 命中 field at +0x74), seven weekday shop lists FW_Theodora_<day> (about 40 a day,
stock 1-2, price by the battalion's 価値), and Theodora's hub row changed from the guild to these lists."""

import sys, struct, json, math, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/repo/fefw-editor')
import msbtx, fefw_core as core
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
DAYS = ['月', '火', '水', '木', '金', '土', '日']

L = SK('/home/claude/gd/x/GameData/Legion.bin'); LN = [f[0] for f in L.t['fields']]
LK = list(L.rows)
for i, k in enumerate(LK): assert struct.unpack_from('<H', L.K.data, L.rows[k] + 0x10)[0] == i if isinstance(L.rows[k], int) else True
REAL = [(i, k) for i, k in enumerate(LK) if L.get(k, LN.index('計略')) and L.get(k, LN.index('人数'))]
PRICE = {1: 1000, 2: 2000, 3: 4000, 4: 8000, 5: 15000}
I = SK(P); N = [f[0] for f in I.F]
SRC = 'IID_FW_Mount_00'
deeds = []
for n, (row, k) in enumerate(REAL):
    iid = 'IID_FW_Legion_%02d' % n
    if iid not in I.rows: I.clone(SRC, iid)
    I.sptr(iid, 0, 'MIID_FW_Legion_%02d' % n); I.sptr(iid, 2, 'MIID_H_FW_Legion')
    for fld in ('物理攻撃', '魔法攻撃', '物理防御', '魔法防御'): I.num(iid, N.index(fld), 0)
    I.num(iid, N.index('命中'), row)
    t = L.get(k, LN.index('価値')); I.num(iid, N.index('値段'), PRICE[t]); I.num(iid, N.index('売値'), 0)
    deeds.append((iid, t))
like = I.get(SRC, 0); likeh = I.get(SRC, 2)
I.save(P)
I = SK(P)
for (iid, t), (row, k) in zip(deeds, REAL): assert I.get(iid, N.index('命中')) == row and I.get(iid, N.index('物理攻撃')) == 0
C = zstandard.ZstdCompressor(level=19)
for lang, d, pre, hlp in (('USen', 'usen/USen', 'Contract: ', 'Theodora sends this battalion to your army.\nNeeds the Battalion Contracts patch.'), ('CNzh', 'usen/CNzh', '契约：', '西奥多拉会将这支军团派往你的军队。\n需要Battalion Contracts补丁。')):
    import glob
    lf = (glob.glob('/home/claude/msg_in/%s/Legion.msbt.zst' % d) + glob.glob('/home/claude/msg_in/%s/*/Legion.msbt.zst' % d) + glob.glob('/home/claude/msg_in/usen/USen/Legion.msbt.zst'))[0]
    LM, _ = msbtx.load(lf); print(lang, lf)
    fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn)
    def put(lab, txt, lk):
        bb = (txt + '\x00').encode()
        if lab in M.labels: M.texts[M.labels[lab]] = bb
        else: M.add(lab, bb, lk)
    put('MIID_H_FW_Legion', hlp, likeh)
    for n, (row, k) in enumerate(REAL):
        nm = LM.texts[LM.labels[L.get(k, 0)]].split(b'\x0e')[0].split(b'\x00')[0].decode('utf8')
        assert nm and all(ord(c) >= 0x20 for c in nm), (k, nm)
        put('MIID_FW_Legion_%02d' % n, pre + nm, like)
    open(fn, 'wb').write(C.compress(M.encode()))
# shops
K = IsFile(open(P, 'rb').read()); RS = 112
def state():
    a = [t - 8 for t, (k, v) in K.ptr.items() if k == 's' and K.pstr(v) == '店' and K.ptr.get(t + 24, ('x',))[0] == 'd' and K.ptr.get(t + 32, ('x',))[0] == 'd'][0]
    return a, struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 40)[1]
def gmax():
    a, cnt, first = state(); m = 0
    for r in range(cnt):
        h = first + 48 * r; m = max(m, struct.unpack_from('<H', K.data, h + 0x16)[0]); c = struct.unpack_from('<H', K.data, h + 0x12)[0]
        if (h + 0x20) in K.ptr:
            bb = K.target(h + 0x20)[1]
            for j in range(c): m = max(m, struct.unpack_from('<H', K.data, bb + RS * j + 0x16)[0])
    return m
lab = {n: l for l, n in K.labels}
mk = lab['帝都ダグシオン_市場']; tb0 = K.target(mk + 0x20)[1]
TB = bytes(K.data[tb0:tb0 + RS]); TP = {t - tb0: K.ptr[t] for t in K.ptr if tb0 <= t < tb0 + RS}
HB = bytes(K.data[mk:mk + 48]); HP = {t - mk: K.ptr[t] for t in K.ptr if mk <= t < mk + 48}
gid = gmax(); made = 0
for d, day in enumerate(DAYS):
    name = 'FW_Theodora_' + day
    if name in lab: continue
    rows = [(iid, PRICE[t], 1 + (i + d) % 2) for i, (iid, t) in enumerate(deeds) if (i + 2 * d) % 3 == 0 or (i * 5 + d) % 11 == 0]
    a, cnt, first = state(); at = first + 48 * cnt
    K.insert(at, 48); a, cnt, first = state(); at = first + 48 * cnt
    K.data[at:at + 48] = HB
    for rel, v in HP.items(): K.ptr[at + rel] = v
    K.set_ptr(at + 8, ('s', name)); gid += 1
    struct.pack_into('<H', K.data, at + 0x10, cnt); struct.pack_into('<H', K.data, at + 0x12, len(rows)); struct.pack_into('<H', K.data, at + 0x16, gid)
    blob = K.append(bytes(RS * len(rows)))
    a, cnt, first = state(); at = first + 48 * cnt
    K.set_ptr(at + 0x20, ('d', blob))
    for j, (iid, pr, st) in enumerate(rows):
        o = blob + RS * j; K.data[o:o + RS] = TB
        for rel, v in TP.items(): K.ptr[o + rel] = v
        gid += 1; struct.pack_into('<H', K.data, o + 0x10, j); struct.pack_into('<H', K.data, o + 0x16, gid)
        if j: K.ptr.pop(o + 32, None); struct.pack_into('<Q', K.data, o + 32, 0)
        K.set_ptr(o + 40, ('s', iid))
        K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
        struct.pack_into('<H', K.data, o + 104, pr); K.data[o + 107] = st; K.data[o + 108] = st
    K.labels.append([at, name]); K.labels.sort(key=lambda l: l[0]); struct.pack_into('<H', K.data, a + 0x12, cnt + 1); made += 1
open(P, 'wb').write(K.encode())
print('contracts', len(deeds), 'shops', made)
