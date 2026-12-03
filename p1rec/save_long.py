"""Saves: add Long (Lv 50 War Monk, built from that save's Yang Jie record) to the live army and to the Part 2
clear roster, and give Fianna a Zerberus +3 in both. usage: save_long.py <file name in saveout_long>"""
import sys, struct, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/lord195'); sys.path.insert(0, '/home/claude/work160')
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/save143')
import fefw_core as core
from bat2 import real_records
from num import num_at
from rl import route_lists
from sk import SK
H = core.id_hash
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
_orig = core.SaveTree.splice; NOCHECK = []
def _splice(self, owner, at, length, insert):
    try: return _orig(self, owner, at, length, insert)
    except core.SaveError: NOCHECK.append(at); return _ns['splice_nocheck'](self, owner, at, length, insert)
core.SaveTree.splice = _splice
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
I = SK(G + 'Item.bin'); ROW = {H(k): n for n, k in enumerate(I.rows) if k}
LONG, YJ, FIA = H('PID_ロン'), H('PID_ヨーカイ'), H('PID_フィアナ')
GAIN = [36, 34, 36, 34, 36, 22, 26, 36, 26]; PROG = [75, 30, 75, 30, 75, 5, 95, 75, 95]
SUB = {H(a): H(b) for a, b in [('SID_破戒僧', 'SID_気の熟知'), ('SID_活力結界＋', 'SID_FW_逆掌＋'), ('SID_活力結界', 'SID_FW_逆掌'),
                               ('SID_マジックカット', 'SID_FW_陰陽転'), ('SID_活人拳', 'SID_暗殺拳'), ('SID_ライブ', 'SID_FW_内息'),
                               ('SID_破戒僧の教え', 'SID_調魂＋')]}
ARTS = [H(x) for x in ('SID_FW_陰陽転', 'SID_暗殺拳', 'SID_精霊拳', 'SID_豪拳一撃')]
ABIL = [H(x) for x in ('SID_格闘術の深奥', 'SID_白魔術の深奥', 'SID_FW_逆掌＋', 'SID_神命', 'SID_調魂＋')]
WEAPONS = ['IID_銀の籠手＋３', 'IID_反撃の籠手＋３', 'IID_ジャマダハル＋３']
ZER = H('IID_ツェルベロス＋３'); POTS = [H(x) for x in ('IID_調合薬', 'IID_特効薬', 'IID_傷薬')]
def squad_at(q, st, end):
    for j in range(end - 11, st, -1):
        if q[j] == 4 and q[j + 1] == 0 and q[j + 2] == 5 and q[j + 3] <= 16:
            s = j + 4 + 8 * q[j + 3]
            if 7 <= end - s <= 10 and not any(q[s + 7:end]): return s
    return None
def clean(q, v):
    t = core.tail_at(q, v.start, v.end); q[t - 9] = 0
    s = squad_at(q, v.start, v.end)
    if s is not None: q[s:s + 7] = b'\x00\x00\x00\x00\x00\xff\xff'

fn = sys.argv[1]; path = '/home/claude/p1rec/saveout_long/' + fn
raw = open(path, 'rb').read(); p = bytearray(core.unpack(raw)); log = []
f = core.SaveFile(p); units = f.units()
def find(pid):
    f = core.SaveFile(p); return f, next((x for x in f.units() if x.person == pid), None)
f, lg = find(LONG); f, yj = find(YJ)
if lg is None and yj is not None:
    p = bytearray(core.copy_unit(f, yj, f)); f = core.SaveFile(p); u = f.units()[-1]
    struct.pack_into('<I', p, u.start + 10, LONG)
    used_ids = {bytes(p[x.start + 18:x.start + 26]) for x in f.units()[:-1]}
    rid = bytearray(p[u.start + 18:u.start + 26]); k = 1
    while bytes(rid) in used_ids:
        struct.pack_into('<Q', rid, 0, (struct.unpack('<Q', bytes(p[u.start + 18:u.start + 26]))[0] + 0x9E3779B1 * k) & 0xFFFFFFFFFFFFFFFF); k += 1
    p[u.start + 18:u.start + 26] = rid
    for i, (g, pr) in enumerate(zip(GAIN, PROG)):
        struct.pack_into('<h', p, u.start + 37 + 2 * i, g); p[u.start + 26 + i] = pr
    f, u = find(LONG)
    # battalion off, unit number free
    g = core.gear(f, u)
    if g and g.legion:
        p = bytearray(core.with_gear(f, u, g, g.ride, None)); f, u = find(LONG)
    a = num_at(p, u)
    if a is not None:
        used = {p[num_at(p, x)] for x in f.units() if x.person != LONG and num_at(p, x) is not None}
        p[a] = next(i for i in range(1, 250) if i not in used)
        g = core.gear(f, u)
    # skills
    lists = [list(l) for l in u.skill_lists]
    learned = [SUB.get(x, x) for x in lists[5]]
    for x in ARTS + ABIL + [H('SID_バトルラッシュ'), H('SID_FW_逆掌')]:
        if x not in learned: learned.append(x)
    seen = set(); learned = [x for x in learned if not (x in seen or seen.add(x))]
    for idx, new in ((6, learned), (1, ARTS), (4, ARTS), (2, ABIL)):
        f, u = find(LONG); p = bytearray(core.with_skill_list(f, u, idx, new))
    # items
    f, u = find(LONG); its = core.unit_items(f, u)
    keep = [x for x in its if not x.magic][3:]; mag = []
    for x in its:
        if not x.magic: continue
        if x.id == H('IID_ライブ'):
            ex = bytearray(x.extra) if x.extra else bytearray()
            if ex: struct.pack_into('<H', ex, 0, ROW[H('IID_FW_内息')])
            mag.append(core.Item(H('IID_FW_内息'), bytes(ex), True))
        else: mag.append(x)
    p = bytearray(core.with_items(f, u, [core.Item(H(w)) for w in WEAPONS] + keep + mag))
    f, u = find(LONG)
    log.append(('Long added', 'lvl', p[u.start + 59], 'gains', u.stats, 'items', len(core.unit_items(f, u))))
elif lg is not None: log.append(('Long already present',))
else: log.append(('no Yang Jie in army - Long not added',))

# clear roster
r = route_lists(p)
if r is not None:
    f, T, i, ks, L = r
    slot = max(range(9), key=lambda j: len(L[j]))
    if L[slot] and LONG not in {v.person for v in L[slot]}:
        fl, lu = find(LONG)
        if lu is not None:
            sT = core.SaveTree.read(p); node = sT.node_at(lu.start); ro = L[slot]; at = ro[-1].end; cnt_at = T.nodes[ks[slot]].start + 5
            assert p[cnt_at] == len(ro), (p[cnt_at], len(ro))
            p = bytearray(T.splice(ks[slot], at, 0, sT.copy_object(node, at))); p[cnt_at] = len(ro) + 1
            f, T, i, ks, L = route_lists(p); v = next(x for x in L[slot] if x.person == LONG); clean(p, v)
            log.append(('roster slot', slot, 'now', len(L[slot])))
    elif not L[slot]: log.append(('clear roster empty',))

# Fianna: Zerberus +3 in the army and in the clear roster
n = 0
for blk in ('UnitPool', 'GameUserData'):
    done = set()
    while True:
        f = core.SaveFile(p); todo = None
        for u in real_records(f, blk):
            if u.person != FIA or u.start in done: continue
            its = core.unit_items(f, u)
            if any(x.id == ZER for x in its): done.add(u.start); continue
            todo = (u, its); break
        if not todo: break
        u, its = todo; nrm = [x for x in its if not x.magic]; mg = [x for x in its if x.magic]
        if len(nrm) >= 6:
            d = next((k for k, x in enumerate(nrm) if x.id in POTS), len(nrm) - 1); del nrm[d]
        p = bytearray(core.with_items(f, u, nrm + [core.Item(ZER)] + mg)); n += 1
log.append(('Fianna Zerberus+3 added to', n, 'record(s)'))
core.SaveTree.read(p); core.SaveFile(p).units()
os.makedirs('/home/claude/p1rec/saveout_long2', exist_ok=True)
open('/home/claude/p1rec/saveout_long2/' + fn, 'wb').write(core.pack(raw, p))
print(fn, log, 'nocheck' if NOCHECK else '', flush=True)
