"""Cai sells mounts (Part 3): 27 mount deed items (see p1rec/mount_deeds.py for the code patch that turns a deed into a
mount), seven weekday shop lists FW_Cai_<day>, seven hub rows for Cai in the wealthy district."""
import sys, struct, json, math, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/repo/fefw-editor')
import msbtx, fefw_core as core
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
DAYS = ['月', '火', '水', '木', '金', '土', '日']
RIDES = [r for r in json.load(open('/home/claude/p1rec/rides.json')) if r[0] != 'RID_無し']
TOP = {'RID_ユニコーン', 'RID_赤羽のメガニウス', 'RID_黒羽のマジニウス', 'RID_レッドファルコン'}; BASE = {'RID_馬', 'RID_オルニウス', 'RID_ペガサス', 'RID_バウ'}
def tier(r):
    if r[4]: return 5
    if r[0] in TOP: return 4
    if 'デフォルト' in r[0]: return 1
    if r[0] in BASE: return 2
    return 3
PRICE = {1: 2000, 2: 4000, 3: 8000, 4: 15000, 5: 30000}
I = SK(P); N = [f[0] for f in I.F]
SRC = [k for k in I.rows if I.get(k, 4) == 14 and I.get(k, 5) == 22 and I.get(k, 72) == 43][0]
deeds = []
for n, r in enumerate(RIDES):
    iid = 'IID_FW_Mount_%02d' % n
    if iid not in I.rows: I.clone(SRC, iid)
    I.sptr(iid, 0, 'MIID_FW_Mount_%02d' % n); I.sptr(iid, 2, 'MIID_H_FW_Mount')
    key = core.fnv1_64(r[0].encode())
    for fld, v in zip(('物理攻撃', '魔法攻撃', '物理防御', '魔法防御'), struct.unpack('<4h', struct.pack('<Q', key))): I.num(iid, N.index(fld), v)
    I.num(iid, N.index('値段'), PRICE[tier(r)]); I.num(iid, N.index('売値'), 0)
    deeds.append((iid, tier(r)))
like = I.get(SRC, 0); likeh = I.get(SRC, 2)
I.save(P)
I = SK(P)
for (iid, t), r in zip(deeds, RIDES):
    b = b''.join(struct.pack('<h', I.get(iid, N.index(f))) for f in ('物理攻撃', '魔法攻撃', '物理防御', '魔法防御')); assert struct.unpack('<Q', b)[0] == core.fnv1_64(r[0].encode()), iid
C = zstandard.ZstdCompressor(level=19)
for lang, pre, hlp in (('USen', 'Mount Deed: ', 'Cai delivers this mount to your stable.\nNeeds the Mount Deeds patch.'), ('CNzh', '坐骑契约：', '凯会将这匹坐骑送到你的马厩。\n需要Mount Deeds补丁。')):
    fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn)
    def put(lab, txt, lk):
        bb = (txt + '\x00').encode()
        if lab in M.labels: M.texts[M.labels[lab]] = bb
        else: M.add(lab, bb, lk)
    put('MIID_H_FW_Mount', hlp, likeh)
    for n, r in enumerate(RIDES): put('MIID_FW_Mount_%02d' % n, pre + r[1], like)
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
    name = 'FW_Cai_' + day
    if name in lab: continue
    rows = [(iid, PRICE[t], 1 + (i + d) % 2) for i, (iid, t) in enumerate(deeds) if (i + d) % 2 == 0 or (i * 3 + d) % 7 == 0]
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
print('deeds', len(deeds), 'shops', made)
# hub rows
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル', '配置座標', 'y', 'z', '角度')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def pos(o): return tuple(struct.unpack_from('<f', F.data, o + OFF[k])[0] for k in ('配置座標', 'y', 'z', '角度'))
def has_pos(o): return (o + OFF['配置座標']) not in F.ptr and any(F.data[o + OFF['配置座標']:o + OFF['配置座標'] + 4])
G3 = 'キャラ_A30_3部'
anna = [o for o in rows_of(G3) if s(o + OFF['識別ラベル']) == 'アンナさんの店'][0]; ap = pos(anna)
taken = [pos(o) for o in rows_of(G3) if has_pos(o)]
cand = []
for lo_, n in F.labels:
    if n.startswith('キャラ') and 'A30' in n and '1部' in n:
        for o in rows_of(n):
            if has_pos(o):
                p = pos(o)
                if abs(p[1] - ap[1]) < 6.0 and 6 < math.dist(p[:3], ap[:3]) < 140: cand.append(p)
cand.sort(key=lambda p: math.dist(p[:3], ap[:3]))
spot = next(p for p in cand if all(math.dist(p[:3], q[:3]) >= 5.5 for q in taken))
existing = {s(o + OFF['識別ラベル']) for o in rows_of(G3)}; n = 0
for d in DAYS:
    labl = 'カイ_FW店_' + d
    if labl in existing: continue
    a = [o for o in rows_of(G3) if s(o + OFF['識別ラベル']) == 'アンナさんの店'][0]
    o = append_row(G3, rs, a)
    F.set_ptr(o + OFF['個人'], ('s', 'PID_カイ')); F.set_ptr(o + OFF['識別ラベル'], ('s', labl))
    for k, v in zip(('配置座標', 'y', 'z', '角度'), spot): struct.pack_into('<f', F.data, o + OFF[k], v)
    set_scripts(o, sl, [('曜日指定', [d]), ('加入中', ['カイ']), ('施設アクセス可拡張', ['Shop', 'FW_Cai_' + d]), ('施設開始拡張', ['月会話', 'Shop', 'FW_Cai_' + d])]); n += 1
open(P, 'wb').write(F.encode())
print('hub rows', n, 'spot', [round(x, 1) for x in spot[:3]])
