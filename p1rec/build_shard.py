"""1.4 wip: Megalith Shard (Orpheus's recruit item, x5), one chest per Megalith dungeon, Gilchris -> Soldier,
Lechner -> Hunter, iron starting gear for the recruits that had Silver +3."""
import sys, struct, math, os, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from sk import SK
import msbtx, zstandard
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
IID = 'IID_FW_石標の欠片'
# ---- Person
P = SK(G + 'Person.bin')
fi = lambda n: [j for j, f in enumerate(P.F) if f[0] == n][0]
J = fi('兵種'); 
def setjob(pid, jid):
    a = P.o(pid) + P.F[J][3]; print(pid, P.get(pid, J), '->', jid, P.K.ptr.get(a)); P.K.set_ptr(a, ('s', jid))
setjob('PID_ギルキルス', 'JID_兵士'); setjob('PID_レヒネル', 'JID_猟兵')
GEAR = {'ギルキルス': ['IID_鉄の槍', 'IID_鉄の斧'], 'チルネシュ': ['IID_鉄の剣', 'IID_鉄の弓'], 'チェイエン': ['IID_鉄の弓'],
        'ヒョウシ': ['IID_鉄の槍', 'IID_鉄の斧'], 'ダヤン': ['IID_鉄の剣'], 'オルフェウス': ['IID_鉄の籠手']}
for n, g in GEAR.items():
    old = P.get('PID_' + n, 11); assert all('銀' in x and x.endswith('＋３') for x in old) and len(old) == len(g), old
    P.strs('PID_' + n, 11, g)
P.save(G + 'Person.bin')
P = SK(G + 'Person.bin'); print({n: P.get('PID_' + n, 11) for n in GEAR}, P.get('PID_ギルキルス', J), P.get('PID_レヒネル', J))
# ---- Item
I = SK(G + 'Item.bin')
if IID not in I.rows:
    I.clone('IID_FW_ソレルの許可', IID)
    for j, f in enumerate(I.F):
        if f[0] == '名前': I.sptr(IID, j, 'MIID_FW_MegalithShard')
        if f[0] == 'ヘルプ': I.sptr(IID, j, 'MIID_H_FW_MegalithShard')
    I.save(G + 'Item.bin')
I = SK(G + 'Item.bin'); a, b = 'IID_FW_ソレルの許可', IID
print('item diff', [(I.F[j][0], I.get(a, j), I.get(b, j)) for j in range(len(I.F)) if I.get(a, j) != I.get(b, j)])
# ---- scout rows
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]; t = sc.types[si['type']]; rs = t['rs']
cur = None; n = 0; ref = None
for r in range(si['count']):
    o = si['rows'] + rs * r; cur = key(K, o) or cur
    if cur == 'PID_カストール' and ref is None: ref = bytes(K.data[o + 80:o + 96])
    if cur == 'PID_オルフェウス':
        K.data[o + 72] = 1; K.data[o + 80:o + 96] = ref; K.set_ptr(o + 80, ('s', IID)); struct.pack_into('<H', K.data, o + 96, 5); n += 1
assert n == 9; open(G + 'Reliance.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); cur = None
for r in range(si['count']):
    o = si['rows'] + rs * r; k = key(K, o); cur = k or cur
    if cur == 'PID_オルフェウス' and k: print(cur, [cell(K, o, f) for f in t['fields']])
# ---- chests
os.makedirs(G + 'HubDispos', exist_ok=True)
for d in ('041', '044', '045', '046', '047'):
    src = '/home/claude/gd/x/GameData/HubDispos/Dng_%s.bin' % d; dst = G + 'HubDispos/Dng_%s.bin' % d
    assert not os.path.exists(dst), dst
    F = IsFile(open(src, 'rb').read()); S = Schema(F)
    ot = [S.types[i['type']] for i in S.inst if i['name'] == 'オブジェクト'][0]; rs = ot['rs']; fo = {f[0]: f[3] for f in ot['fields']}; ff = {f[0]: f for f in ot['fields']}
    lt = [S.types[i['type']] for i in S.inst if i['name'] == 'ロケータ'][0]; lo_ = {f[0]: f[3] for f in lt['fields']}
    def grp(name):
        lo = F.find_label(name); return lo, struct.unpack_from('<H', F.data, lo + 0x12)[0], F.target(lo + 0x20)[1]
    _, c, b = grp('ロケータ_A1'); loc = None
    for q in range(c):
        o = b + lt['rs'] * q
        if F.target(o + lo_['配置ラベル'])[1] == 'A2から': loc = struct.unpack_from('<4f', F.data, o + lo_['x'])
    assert loc, d
    x, y, z, yaw = loc; ry = math.radians(yaw); cx, cz = x + 2.2 * math.cos(ry), z - 2.2 * math.sin(ry)
    lo, c, b = grp('オブジェクト_A1')
    objs = [struct.unpack_from('<3f', F.data, b + rs * q + fo['x']) for q in range(c)]
    near = min(math.dist((cx, y, cz), p) for p in objs)
    tm = [b + rs * q for q in range(c) if F.data[b + rs * q + fo['タイプ']] == 1][0]
    tb = bytes(F.data[tm:tm + rs]); tp = {s_ - tm: F.ptr[s_] for s_ in F.ptr if tm <= s_ < tm + rs}
    end = b + rs * c; F.insert(end, rs); lo, c, b = grp('オブジェクト_A1')
    F.data[end:end + rs] = tb
    for rel, v in tp.items(): F.ptr[end + rel] = v
    gid = max(struct.unpack_from('<H', F.data, b + rs * k + 0x16)[0] for k in range(c))
    struct.pack_into('<H', F.data, end + 0x10, c); struct.pack_into('<H', F.data, end + 0x16, gid + 1); struct.pack_into('<H', F.data, lo + 0x12, c + 1)
    struct.pack_into('<3f', F.data, end + fo['x'], cx, y, cz)
    ao = fo['角度']; cnt = struct.unpack_from('<H', F.data, end + ao)[0]; assert cnt == 3
    arr = F.append(struct.pack('<3f', 0.0, yaw, 0.0)); F.set_ptr(end + ao + 8, ('d', arr))
    to = fo['タイプ引数']; arr = F.append(bytes(16))
    for q in range(2): F.set_ptr(arr + 8 * q, ('s', IID))
    struct.pack_into('<HH', F.data, end + to, 2, 8); F.set_ptr(end + to + 8, ('d', arr))
    open(dst, 'wb').write(F.encode())
    # verify: old rows unchanged, new row as intended
    A = IsFile(open(src, 'rb').read()); B = IsFile(open(dst, 'rb').read())
    def allrows(K):
        S = Schema(K); out = []
        for l, nm in K.labels:
            for i in S.inst:
                pass
        for nm in [nm for l, nm in K.labels]:
            base = nm.split('_')[0]
            tt = None
            for i in S.inst:
                if base.startswith(i['name']) and (tt is None or len(i['name']) > len(tt[0])): tt = (i['name'], S.types[i['type']])
            if tt is None or nm == tt[0]: continue
            lo = K.find_label(nm); cc = struct.unpack_from('<H', K.data, lo + 0x12)[0]
            if not cc: out.append((nm, [])); continue
            bb = K.target(lo + 0x20)[1]
            out.append((nm, [[cell(K, bb + tt[1]['rs'] * q, f) for f in tt[1]['fields']] for q in range(cc)]))
        return out
    ra, rb = allrows(A), allrows(B); assert len(ra) == len(rb)
    for (na, xa), (nb, xb) in zip(ra, rb):
        assert na == nb
        if na == 'オブジェクト_A1': assert xb[:-1] == xa and len(xb) == len(xa) + 1; new = xb[-1]
        else: assert xa == xb, na
    raw = open(dst, 'rb').read(); s0, ds, n1, n2 = struct.unpack_from('<IIII', raw, 0); sl = struct.unpack_from('<%dQ' % n1, raw, 0x20 + ds); assert len(sl) == len(set(sl))
    print(d, 'locator', [round(v, 1) for v in loc], 'chest', (round(cx, 1), y, round(cz, 1)), 'nearest object', round(near, 1), new[1], [struct.unpack('<f', struct.pack('<I', v))[0] if isinstance(v, int) else v for v in new[3:6]], new[6:9])
