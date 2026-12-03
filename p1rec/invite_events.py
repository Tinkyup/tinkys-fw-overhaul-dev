"""The 'can be recruited' switch of a person (勧誘_<name>) is only turned on by the timeline step メインスカウト許可, which each
route runs once (Feb-Mar of Part 1). A save that is already past that step never gets the switch for people added to that
list afterwards, so they read 'Not Recruitable' (scout check 0x911a00: mask 0x10 when 勧誘 is 0). Catch-up: one walk-in
event range around the Part 1 Dagsion spot of every person the mod added to that list, which turns the switch on
(フラグオン, the script the game's own walk-through ranges use), only once recruiting is open (同期_日付_スカウト可能_メインPC)."""
import sys, struct, collections
src = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0]; exec(src)
sys.path.insert(0, '/home/claude/gd')
from dump import cell
rs, sl = CH; rse, sle = EV
def allow(path):
    K = IsFile(open(path, 'rb').read()); h = K.find_label('メインスカウト許可'); c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]; out = []
    for q in range(c):
        o = b + 216 * q; a = K.target(o + 48)[1]; out.append(K.target(a)[1])
    return out
van = allow('/home/claude/gd/x/GameData/Timeline_Com.bin'); mod = allow(P.replace('HubDispos/Hub_000.bin', 'Timeline_Com.bin'))
ADD = [m for m in mod if m not in van]
et = [S.types[i['type']] for i in S.inst if i['name'] == 'イベント範囲'][0]; eo = {}
for f in et['fields']: eo.setdefault(f[0], f[3])
fx = [f[3] for f in et['fields'] if f[1] == 'f32']; assert len(fx) == 7
def find_tmpl():
    for l, n in F.labels:
        if n.startswith('イベントKAI_A1_1部'):
            c = struct.unpack_from('<H', F.data, l + 0x12)[0]; b = F.target(l + 0x20)[1]
            for q in range(c):
                if s(b + rse * q + eo['配置ラベル']) == '下層から中層門通行禁止イベント用フラグ': return b + rse * q
GROUP = 'イベント_A1_1部'
lo, c, b = grp(GROUP); have = {s(b + rse * q + eo['配置ラベル']) for q in range(c)}
lo, c, b = grp('キャラ_A1_1部'); spots = collections.OrderedDict()
for q in range(c):
    o = b + rs * q; lb = s(o + 40) or ''; nm = (s(o + 32) or '')[4:]
    if '_FW' in lb and nm in ADD and nm not in [x for v in spots.values() for x in v]:
        spots.setdefault(struct.unpack_from('<3f', F.data, o + 80), []).append(nm)
n = 0
for pos, names in spots.items():
    for k, nm in enumerate(names):
        lab = 'FW_勧誘_' + nm
        if lab in have: continue
        o = append_row(GROUP, rse, find_tmpl())
        F.ptr.pop(o + eo['配置ラベル'], None); F.set_ptr(o + eo['配置ラベル'], ('s', lab))
        size = 12.0 + 4.0 * k
        struct.pack_into('<7f', F.data, o + fx[0], pos[0], pos[1], pos[2], 0.0, size, 6.0, size)
        set_scripts(o, sle, [('フラグチェック', ['同期_日付_スカウト可能_メインPC']), None, None, None, None, ('フラグオン', ['勧誘_' + nm])]); n += 1
open(P, 'wb').write(F.encode())
print('rows added', n, 'spots', len(spots), 'not placed (no Part 1 Dagsion row):', [m for m in ADD if m not in [x for v in spots.values() for x in v]])
F2 = IsFile(open(P, 'rb').read()); l = F2.find_label(GROUP); c = struct.unpack_from('<H', F2.data, l + 0x12)[0]; b = F2.target(l + 0x20)[1]
fl = lambda v: round(struct.unpack('<f', struct.pack('<I', v))[0], 1) if isinstance(v, int) and v > 1000 else v
for q in list(range(c))[-3:]: print([fl(v) for v in [cell(F2, b + rse * q, f) for f in et['fields']]], struct.unpack_from('<HHHH', F2.data, b + rse * q + 0x10))
raw = open(P, 'rb').read(); s0, ds, n1, n2 = struct.unpack_from('<IIII', raw, 0); slots_ = struct.unpack_from('<%dQ' % n1, raw, 0x20 + ds); assert len(slots_) == len(set(slots_))
