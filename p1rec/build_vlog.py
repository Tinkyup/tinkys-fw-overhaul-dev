"""1.4 wip: Orpheus's Voice Logs No. 001-006 (pickup spots by the six Grand Megaliths), recruit needs No. 006,
data-form look on his Dagsion row, scout talk about his search for Anatolia. Replaces build_shard's shard + chests."""
import sys, struct, math, os
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
DNG = [('040', 1), ('041', 2), ('044', 3), ('045', 4), ('046', 5), ('047', 6)]
IID = lambda n: 'IID_FW_音声記録_%03d' % n
# ---- items
I = SK(G + 'Item.bin'); assert 'IID_FW_石標の欠片' not in I.rows
for _, n in DNG:
    I.clone('IID_FW_ソレルの許可', IID(n))
    for j, f in enumerate(I.F):
        if f[0] == '名前': I.sptr(IID(n), j, 'MIID_FW_VoiceLog%03d' % n)
        if f[0] == 'ヘルプ': I.sptr(IID(n), j, 'MIID_H_FW_VoiceLog%03d' % n)
I.save(G + 'Item.bin'); I = SK(G + 'Item.bin')
for _, n in DNG: print(IID(n), [(I.F[j][0], I.get(IID(n), j)) for j in range(len(I.F)) if I.get('IID_FW_ソレルの許可', j) != I.get(IID(n), j)])
# ---- scout rows
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]; t = sc.types[si['type']]; rs = t['rs']
cur = None; n = 0; ref = None
for r in range(si['count']):
    o = si['rows'] + rs * r; cur = key(K, o) or cur
    if cur == 'PID_カストール' and ref is None: ref = bytes(K.data[o + 80:o + 96])
    if cur == 'PID_オルフェウス':
        assert K.data[o + 72] == 0; K.data[o + 72] = 1; K.data[o + 80:o + 96] = ref; K.set_ptr(o + 80, ('s', IID(6))); struct.pack_into('<H', K.data, o + 96, 1); n += 1
assert n == 9; open(G + 'Reliance.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); cur = None
for r in range(si['count']):
    o = si['rows'] + rs * r; k = key(K, o); cur = k or cur
    if cur == 'PID_オルフェウス' and k: print(cur, [cell(K, o, f) for f in t['fields']])
# ---- pickup spots
def allrows(K):
    S = Schema(K); out = []
    for nm in [nm for l, nm in K.labels]:
        tt = None
        for i in S.inst:
            base = {'キャ': '配置', 'イベ': 'イベント範囲', 'ロケ': 'ロケータ', 'オブ': 'オブジェクト'}.get(nm[:2])
            if nm != i['name'] and base == i['name']: tt = S.types[i['type']]
        if tt is None: continue
        lo = K.find_label(nm); cc = struct.unpack_from('<H', K.data, lo + 0x12)[0]; bb = K.target(lo + 0x20)[1] if cc else 0
        rows = []
        for q in range(cc):
            row = []
            for f in tt['fields']:
                try: row.append(cell(K, bb + tt['rs'] * q, f))
                except KeyError: row.append('?')
            rows.append(row)
        out.append((nm, rows))
    return out
for d, n in DNG:
    src = '/home/claude/gd/x/GameData/HubDispos/Dng_%s.bin' % d; dst = G + 'HubDispos/Dng_%s.bin' % d
    F = IsFile(open(src, 'rb').read()); S = Schema(F)
    ot = [S.types[i['type']] for i in S.inst if i['name'] == 'オブジェクト'][0]; rs = ot['rs']; fo = {}
    for f in ot['fields']: fo.setdefault(f[0], f[3])
    lt = [S.types[i['type']] for i in S.inst if i['name'] == 'ロケータ'][0]; lo_ = {f[0]: f[3] for f in lt['fields']}
    def grp(name):
        lo = F.find_label(name); return lo, struct.unpack_from('<H', F.data, lo + 0x12)[0], F.target(lo + 0x20)[1]
    _, c, b = grp('ロケータ_A1'); loc = None
    for q in range(c):
        o = b + lt['rs'] * q
        if F.target(o + lo_['配置ラベル'])[1] == 'A2から': loc = struct.unpack_from('<4f', F.data, o + lo_['x'])
    x, y, z, yaw = loc; ry = math.radians(yaw); cx, cz = x + 3.0 * math.sin(ry), z + 3.0 * math.cos(ry)   # 3 units down the approach, on its centre line
    lo, c, b = grp('オブジェクト_A1')
    tm = [b + rs * q for q in range(c) if F.data[b + rs * q + fo['タイプ']] == 1][0]
    aes = struct.unpack_from('<HH', F.data, tm + fo['角度'])[1]
    tb = bytearray(F.data[tm:tm + rs]); end = b + rs * c; F.insert(end, rs); lo, c, b = grp('オブジェクト_A1')
    for f in ot['fields']:            # blank every field of the copy
        if f[1] == 'string' or f[1] == 'data': tb[f[3]:f[3] + 8] = bytes(8)
        elif f[1].endswith('[]'): struct.pack_into('<HH', tb, f[3], 0, struct.unpack_from('<HH', tb, f[3])[1]); tb[f[3] + 8:f[3] + 16] = bytes(8)
    F.data[end:end + rs] = tb
    for s_ in [s_ for s_ in F.ptr if end + 32 <= s_ < end + rs]: F.ptr.pop(s_)
    gid = max(struct.unpack_from('<H', F.data, b + rs * k + 0x16)[0] for k in range(c))
    struct.pack_into('<H', F.data, end + 0x10, c); struct.pack_into('<H', F.data, end + 0x16, gid + 1); struct.pack_into('<H', F.data, lo + 0x12, c + 1)
    F.set_ptr(end + fo['配置ラベル'], ('s', 'FW_音声記録_%03d' % n)); F.set_ptr(end + fo['生成モデルID'], ('s', 'Obj_Obj_Gmc_Hub_DropItem_Eff_A000'))
    struct.pack_into('<3f', F.data, end + fo['x'], cx, y, cz); F.data[end + fo['タイプ']] = 4
    arr = F.append(struct.pack('<f', yaw)); struct.pack_into('<HH', F.data, end + fo['角度'], 1, aes); F.set_ptr(end + fo['角度'] + 8, ('d', arr))
    arr = F.append(bytes(8)); F.set_ptr(arr, ('s', IID(n))); struct.pack_into('<HH', F.data, end + fo['タイプ引数'], 1, 8); F.set_ptr(end + fo['タイプ引数'] + 8, ('d', arr))
    sl_ = [(f[3], ot['fields'][j + 1][3]) for j, f in enumerate(ot['fields']) if f[0] == 'スクリプト']; assert len(sl_) == 4
    def setscr(k, name, arg):
        so, ao = sl_[k]; F.set_ptr(end + so, ('s', name)); ar = F.append(bytes(8)); F.set_ptr(ar, ('s', arg))
        struct.pack_into('<HH', F.data, end + ao, 1, 8); F.set_ptr(end + ao + 8, ('d', ar))
    FLAG = lambda m: '拠点_開封_FW_音声記録_%03d' % m
    if n > 1: setscr(0, 'フラグチェック', FLAG(n - 1))
    setscr(3, 'オブジェ実行フラグオン', FLAG(n))
    os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(F.encode())
    A = IsFile(open(src, 'rb').read()); B = IsFile(open(dst, 'rb').read()); ra, rb = allrows(A), allrows(B); assert len(ra) == len(rb) and len(ra) >= 14
    for (na, xa), (nb, xb) in zip(ra, rb):
        assert na == nb
        if na == 'オブジェクト_A1': assert xb[:-1] == xa and len(xb) == len(xa) + 1; new = xb[-1]
        else: assert xa == xb, na
    raw = open(dst, 'rb').read(); s0, ds, n1, n2 = struct.unpack_from('<IIII', raw, 0); sl = struct.unpack_from('<%dQ' % n1, raw, 0x20 + ds); assert len(sl) == len(set(sl))
    fl = lambda v: round(struct.unpack('<f', struct.pack('<I', v))[0], 1) if isinstance(v, int) else v
    print(d, [fl(v) for v in new[3:6]], new[:3], new[6:])
# ---- data form on the Dagsion row
src = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0]; exec(src)
rs, sl = CH; lo, c, b = grp('キャラ_A1_1部'); hit = 0
for q in range(c):
    o = b + rs * q
    if s(o + 40) == 'オルフェウス_FW':
        assert struct.unpack_from('<H', F.data, o + 64)[0] == 0
        arr = F.append(bytes(8)); F.set_ptr(arr, ('s', 'SID_電子兵')); struct.pack_into('<HH', F.data, o + 64, 1, 8); F.set_ptr(o + 64 + 8, ('d', arr)); hit += 1
assert hit == 1; open(P, 'wb').write(F.encode()); print('hub row asset flag set', P)
