"""Standalone 'Playable Maria' pack: base-game GameData + only Maria's changes from the main mod."""
import sys, struct, os, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from transplant import Merger
from sk import SK

VAN = '/home/claude/gd/x/GameData/'
MOD = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
OUT = '/home/claude/maria_pack/04007EF01F8AE000/Playable Maria/romfs/GameData/'
os.makedirs(OUT + 'HubDispos', exist_ok=True)
log = []

def load(p): return IsFile(open(p, 'rb').read())
def inst(F, name):
    S = Schema(F); i = [x for x in S.inst if x['name'] == name][0]; return i, S.types[i['type']]

# ---------- Person.bin: PID_マーナ (not the mod-wide default-class lists, stat caps or bond link)
P = SK(VAN + 'Person.bin'); M = SK(MOD + 'Person.bin'); k = 'PID_マーナ'
names = [f[0] for f in P.F]
for j in [2, 3, 6, 33, 85] + list(range(41, 50)) + list(range(86, 98)):
    a, b = P.get(k, j), M.get(k, j)
    if a != b: P.num(k, j, b)
P.sptr(k, 7, M.get(k, 7))
for j in (11, 12, 13): P.strs(k, j, M.get(k, j))
# 所属: the mod clears the Underworld Army link
j24 = 24; assert names[j24] == '所属'
P.K.set_ptr(P.o(k) + P.F[j24][3], None)
P.save(OUT + 'Person.bin'); log.append('Person: ' + ', '.join(f'{f}={v}' for _, f, v in P.log))

# ---------- Profile.bin: PRF_マーナ
P = SK(VAN + 'Profile.bin'); M = SK(MOD + 'Profile.bin'); k = 'PRF_マーナ'
for j, f in enumerate(M.F):
    a, b = P.get(k, j), M.get(k, j)
    if a == b: continue
    ty = f[1]
    if isinstance(b, list): P.strs(k, j, b)
    elif isinstance(b, str): P.sptr(k, j, b)
    else: P.num(k, j, b)
P.save(OUT + 'Profile.bin'); log.append('Profile: ' + ', '.join(f'{f}={v}' for _, f, v in P.log))

# ---------- helpers for row copies across files
def row_offsets(F, sheet):
    i, t = inst(F, sheet); return {key(F, i['rows'] + t['rs'] * r): i['rows'] + t['rs'] * r for r in range(i['count'])}, t['rs']

def copy_row_keep_header(dst, src, so, do, rs):
    keep = bytes(dst.data[do + 0x10:do + 0x18])
    mg = Merger(dst, src); mg.copy_bytes(so, do, rs)
    dst.data[do + 0x10:do + 0x18] = keep

# ---------- Item.bin: the two Moonstones become normal accessories that carry the song marker
D = load(VAN + 'Item.bin'); S_ = load(MOD + 'Item.bin')
dr, rs = row_offsets(D, 'アイテム'); sr, _ = row_offsets(S_, 'アイテム')
for k in ('IID_天弦・月白', 'IID_闇弦・月白'):
    copy_row_keep_header(D, S_, sr[k], dr[k], rs)
open(OUT + 'Item.bin', 'wb').write(D.encode()); log.append('Item: IID_天弦・月白, IID_闇弦・月白 rows')

# ---------- Skill.bin: Maria's rows and everything they reference
D = load(VAN + 'Skill.bin'); S_ = load(MOD + 'Skill.bin')
dr, rs = row_offsets(D, 'スキル') if any(i['name'] == 'スキル' for i in Schema(D).inst) else (None, None)
sheet = Schema(D).inst[0]['name']
dr, rs = row_offsets(D, sheet); sr, _ = row_offsets(S_, sheet)
ROOTS = ['SID_FW_熱狂の歌（マーナ）', 'SID_FW_冷狂の歌（マーナ）', 'SID_FW_狂騒の歌（マーナ）', 'SID_[e]FW_mk_MariaLook',
         'SID_[e]FW_Maria_encore', 'SID_[e]FW_Moonstone所持', 'SID_[e]FW_tag_Song', 'SID_FW_月下の余韻',
         'SID_FW_月下の余韻曲', 'SID_FW_月下の余韻曲＋']
def strings_in(F, o, n, seen=None):
    """every string reachable from pointer slots in F[o:o+n]"""
    out = set(); seen = seen or set()
    for t in [t for t in F.ptr if o <= t < o + n]:
        kk, v = F.ptr[t]
        if kk == 's': out.add(F.pstr(v) if not isinstance(v, str) else v)
        elif v not in seen:
            seen.add(v); c, es = struct.unpack_from('<HH', F.data, t - 8)
            if 0 < c * es < 1 << 16: out |= strings_in(F, v, c * es, seen)
    return out
need, todo = [], list(ROOTS)
while todo:
    s = todo.pop(0)
    if s in need or s in dr: continue
    assert s in sr, s
    need.append(s)
    for x in strings_in(S_, sr[s], rs):
        if x.startswith('SID_') and x not in dr and x not in need: todo.append(x)
need.sort(key=lambda x: sr[x])   # keep the mod's order
mg = Merger(D, S_); mg.insert_rows(sheet, None, [sr[x] for x in need], rs)
open(OUT + 'Skill.bin', 'wb').write(D.encode()); log.append(f'Skill: {len(need)} rows added: ' + ', '.join(need))
SKILL_ROWS = need

# ---------- Growth.bin: new list LID_マーナ (copied from the mod)
D = load(VAN + 'Growth.bin'); S_ = load(MOD + 'Growth.bin')
def lid_hdr(F, lid):
    for lo, n in F.labels:
        if (F.pstr(n) if not isinstance(n, str) else n) == lid: return lo
assert lid_hdr(D, 'LID_マーナ') is None
sh = lid_hdr(S_, 'LID_マーナ'); scount = struct.unpack_from('<H', S_.data, sh + 0x12)[0]; sblob = S_.target(sh + 0x20)[1]
gi, gt = inst(D, '技能習得')
def all_ids(F):
    i, t = inst(F, '技能習得'); ids = []
    for r in range(i['count']):
        h = i['rows'] + 48 * r; ids.append(struct.unpack_from('<H', F.data, h + 0x16)[0])
        c = struct.unpack_from('<H', F.data, h + 0x12)[0]
        if c: b = F.target(h + 0x20)[1]; ids += [struct.unpack_from('<H', F.data, b + 72 * q + 0x16)[0] for q in range(c)]
    return ids
cnt = gi['count']; at = gi['rows'] + 48 * cnt
gid = max(all_ids(D)) + 1
D.insert(at, 48)
mg = Merger(D, S_)
D.data[at:at + 48] = S_.data[sh:sh + 48]
for t in [t for t in list(D.ptr) if at <= t < at + 48]: D.set_ptr(t, None)
D.set_ptr(at + 0x08, ('s', 'LID_マーナ'))
blob = D.append(bytes(72 * scount))
mg.copy_bytes(sblob, blob, 72 * scount)
for q in range(scount):
    struct.pack_into('<H', D.data, blob + 72 * q + 0x10, q); struct.pack_into('<H', D.data, blob + 72 * q + 0x16, gid + 1 + q)
struct.pack_into('<H', D.data, at + 0x10, cnt); struct.pack_into('<H', D.data, at + 0x16, gid)
struct.pack_into('<H', D.data, at + 0x12, scount); D.set_ptr(at + 0x20, ('d', blob))
D.labels.append([at, 'LID_マーナ']); D.labels.sort(key=lambda l: l[0])
gi2, _ = inst(D, '技能習得'); struct.pack_into('<H', D.data, gi2['at'] + 0x12, cnt + 1)
open(OUT + 'Growth.bin', 'wb').write(D.encode()); log.append(f'Growth: LID_マーナ with {scount} rows')

# ---------- AssetTable.bin: Maria's look rows (same row positions in both files)
D = load(VAN + 'AssetTable.bin'); S_ = load(MOD + 'AssetTable.bin')
di, dt = inst(D, 'アセットテーブル'); si, st = inst(S_, 'アセットテーブル'); rs = dt['rs']
assert di['count'] == si['count']
KW = ('マーナ', 'マリア', 'マルティラ', '月白', 'MariaLook')
changed = []
for r in range(di['count']):
    do, so = di['rows'] + rs * r, si['rows'] + rs * r
    a = [str(cell(D, do, f)) for f in dt['fields']]; b = [str(cell(S_, so, f)) for f in st['fields']]
    if a != b and any(w in ' '.join(b) for w in KW):
        changed.append(r)
for r in changed:
    copy_row_keep_header(D, S_, si['rows'] + rs * r, di['rows'] + rs * r, rs)
open(OUT + 'AssetTable.bin', 'wb').write(D.encode()); log.append(f'AssetTable: rows {changed}')

# ---------- Reliance.bin: Maria's Part 1 recruit (scout) row only. No bond-table row: adding one shifts every
# save's support list (see README).
D = load(VAN + 'Reliance.bin'); S_ = load(MOD + 'Reliance.bin')
si, st = inst(S_, 'スカウト')
src = [si['rows'] + st['rs'] * r for r in range(si['count']) if key(S_, si['rows'] + st['rs'] * r) == 'PID_マーナ']
mg = Merger(D, S_); mg.insert_rows('スカウト', None, src, st['rs'])
open(OUT + 'Reliance.bin', 'wb').write(D.encode()); log.append(f'Reliance: {len(src)} scout row(s) for PID_マーナ')

# ---------- Variable.bin: fast-travel flag for the People tab
D = load(VAN + 'Variable.bin'); S_ = load(MOD + 'Variable.bin')
si, st = inst(S_, '変数'); ni = [f[0] for f in st['fields']].index('変数名')
src = [si['rows'] + st['rs'] * r for r in range(si['count']) if cell(S_, si['rows'] + st['rs'] * r, st['fields'][ni]) == 'ファストトラベル_マーナ']
assert len(src) == 1
mg = Merger(D, S_); mg.insert_rows('変数', None, src, st['rs'])
open(OUT + 'Variable.bin', 'wb').write(D.encode()); log.append('Variable: ファストトラベル_マーナ')

# ---------- HubDispos/Hub_000.bin: Part 1 Thursday recruit spot, Part 3 Dagsion spot
D = load(VAN + 'HubDispos/Hub_000.bin'); S_ = load(MOD + 'HubDispos/Hub_000.bin')
Sch = Schema(S_); ht = [Sch.types[i['type']] for i in Sch.inst if i['name'] == '配置'][0]; hrs = ht['rs']
def grp(F, name):
    lo = F.find_label(name); return lo, struct.unpack_from('<H', F.data, lo + 0x12)[0], F.target(lo + 0x20)[1]
def find(F, g, label):
    lo, c, b = grp(F, g); return [b + hrs * q for q in range(c) if any((b + hrs * q + x) in F.ptr and F.target(b + hrs * q + x)[1] == label for x in (32, 40))]
for g, label in (('キャラ_A1_1部', 'マーナ_FW'), ('キャラ_A1_3部', 'マーナ_FW3部')):
    so = find(S_, g, label); assert len(so) == 1, (g, label, so); so = so[0]
    assert not find(D, g, label)
    lo, c, b = grp(D, g); end = b + hrs * c
    gid = max(struct.unpack_from('<H', D.data, b + hrs * q + 0x16)[0] for q in range(c))
    D.insert(end, hrs); lo, c, b = grp(D, g)
    Merger(D, S_).copy_bytes(so, end, hrs)
    struct.pack_into('<H', D.data, end + 0x10, c); struct.pack_into('<H', D.data, end + 0x16, gid + 1)
    struct.pack_into('<H', D.data, lo + 0x12, c + 1)
    log.append(f'Hub_000: {g} + {label}')
open(OUT + 'HubDispos/Hub_000.bin', 'wb').write(D.encode())

open('/home/claude/maria_pack/build_log.txt', 'w').write('\n'.join(log))
print('\n'.join(log))
