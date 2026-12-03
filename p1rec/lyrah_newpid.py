"""Owner 2026-12-02 (chosen option "New character for Lyrah"): the recruitable Lyrah is her own character PID_FW_ライラー,
so the story's Raksha (PID_ライラー, switched to Raksha's name / mask / empty profile by the global AID_ラクシャ during
Part 1 and Part 2 to chapter 5) is no longer the same unit. Always starts from the backups in p1rec/bak_lyrpid/.
- Person.bin: PID_FW_ライラー = copy of the mod's PID_ライラー (name MPID_Lyra, 識別子 Lyr as the game's other Lyrah rows,
  roster 91, skills, growths, ranks, RID_ライラー, learn set LID_ライラー) with プロフィール PRF_FW_ライラー and アセットフラグ
  AID_FW_ライラー. PID_ライラー back to the game's own row (every field from the base game's Person.bin).
- Profile.bin: PRF_FW_ライラー = copy of the Lyrah entry (row PRF_ライラー) with no condition.
- AssetTable.bin (both files): copies of rows 2210-2213 (Lyrah's own look) with AID_FW_ライラー in place of AID_ライラー,
  inserted after row 2217; rows 2214-2217 lose the !SID_[e]FW_Lyrah_veil added earlier (back to the game's rows).
- Reliance.bin (scout rows, special supports), Facility.bin (perch questions), FacilityScene.bin (facility reaction),
  Situation.bin (Dagsion entry): every PID_ライラー -> PID_FW_ライラー (none of these rows is in the base game).
- Timeline_Com.bin メインスカウト許可: 'ライラー' -> 'FW_ライラー'. Hub_000.bin row ライラー_FW: PID and !キャラ配置済 key.

WARNING (2026-12-03): DO NOT RE-RUN casually. This script restores Person.bin, both AssetTable.bin files (Mods and
'Timeskip looks in Part 1') and the other tables above from bak_lyrpid/ (made 2026-12-02, older than later edits), so
every later edit to those files is silently undone. If it is ever re-run, re-run afterwards every script that edited
those files after 2026-12-02 13:50, at least orpheus_portrait.py and then mount_gate_fix.py (mount_gate_fix.py last:
orpheus_portrait.py also rebuilds both AssetTables from its own backup bak_orpheusface/). Check CHANGES.md for anything
else logged after that time.
"""
import sys, struct, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/work33'): sys.path.insert(0, p)
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from addrow import add_row
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/'; G = R + 'Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_lyrpid/'
TS = R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'
OLD, NEW = 'PID_ライラー', 'PID_FW_ライラー'
def ld(name): return IsFile(open(BK + name, 'rb').read())
def rename_strings(K, old, new, labels=True):
    n = 0
    for sl, (k, v) in list(K.ptr.items()):
        if k == 's' and K.pstr(v) == old: K.set_ptr(sl, ('s', new)); n += 1
    if labels:
        for l in K.labels:
            if l[1] == old: l[1] = new; n += 1
    return n
# ---------------- Person
shutil.copy(BK + 'Person.bin', G + 'Person.bin')
P = SK(G + 'Person.bin'); V = SK('/home/claude/gd/x/GameData/Person.bin')
P.clone(OLD, NEW)
P.sptr(NEW, 21, 'PRF_FW_ライラー'); P.sptr(NEW, 137, 'AID_FW_ライラー')
assert P.F[21][0] == 'プロフィール' and P.F[137][0] == 'アセットフラグ'
for j, f in enumerate(P.F):
    vv, pv = V.get(OLD, j), P.get(OLD, j)
    if vv == pv: continue
    ty = f[1]
    if ty in ('s8', 'u8', 'b8', 's16', 'u16', 'b16', 's32', 'u32'): P.num(OLD, j, vv)
    elif ty in ('string', 'data'):
        if vv is None: a = P.o(OLD) + f[3]; P.K.ptr.pop(a, None); struct.pack_into('<Q', P.K.data, a, 0)
        else: P.sptr(OLD, j, vv)
    elif ty in ('string[]', 'data[]'): P.strs(OLD, j, vv)
    else: raise SystemExit('field type %s %s' % (f[0], ty))
P.save(G + 'Person.bin')
P = SK(G + 'Person.bin')
assert all(P.get(OLD, j) == V.get(OLD, j) for j in range(len(P.F))), 'PID_ライラー not vanilla'
B = SK(BK + 'Person.bin')
diff = [P.F[j][0] for j in range(len(P.F)) if P.get(NEW, j) != B.get(OLD, j)]
assert sorted(diff) == sorted(['プロフィール', 'アセットフラグ']), diff
# ---------------- Profile
K = ld('Profile.bin'); S = Schema(K)
o = add_row(K, S, 'PRF_ライラー', 'PRF_FW_ライラー')
K.set_ptr(o + 48, ('s', 'PRF_FW_ライラー'))
a = o + 32; K.ptr.pop(a + 8, None); struct.pack_into('<HH', K.data, a, 0, 8); struct.pack_into('<Q', K.data, a + 8, 0)
struct.pack_into('<H', K.data, o + 0x10, S.inst[0]['count'])
open(G + 'Profile.bin', 'wb').write(K.encode())
# ---------------- AssetTable (both files)
NEG = '!SID_[e]FW_Lyrah_veil'
for src, dst in ((BK + 'AssetTable.bin', G + 'AssetTable.bin'), (BK + 'AssetTable_timeskip.bin', TS)):
    A = SK(src); rs = A.t['rs']; b0 = A.i['rows']; cnt = A.i['count']; J = 0
    before = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(cnt)]
    for r in range(2210, 2218): assert 'AID_ライラー' in str(before[r][0]), r
    def setcond(o, groups):
        A.rows = {'x': o}; A.nested('x', J, groups)
    for r in (2214, 2215, 2216, 2217):
        setcond(b0 + rs * r, [[x for x in g if x != NEG] for g in before[r][0]])
    at = b0 + rs * 2218; A.K.insert(at, rs * 4)
    for n, r in enumerate((2210, 2211, 2212, 2213)):
        t0 = b0 + rs * r; o = at + rs * n
        A.K.data[o:o + rs] = A.K.data[t0:t0 + rs]
        for sl, v in list(A.K.ptr.items()):
            if t0 <= sl < t0 + rs: A.K.ptr[o + sl - t0] = v; A.K.slot_order.append(o + sl - t0)
        setcond(o, [[('AID_FW_ライラー' if x == 'AID_ライラー' else x) for x in g] for g in before[r][0]])
    ah = A.i['at'] + (rs * 4 if A.i['at'] >= at else 0); struct.pack_into('<H', A.K.data, ah + 0x12, cnt + 4)
    for k in range(cnt + 4): struct.pack_into('<H', A.K.data, b0 + rs * k + 0x10, k)
    A.save(dst)
    A2 = SK(dst); after = [[cell(A2.K, A2.i['rows'] + rs * r, f) for f in A2.F] for r in range(A2.i['count'])]
    assert len(after) == cnt + 4
    for r in range(cnt):
        ra = r if r < 2218 else r + 4
        if r in (2214, 2215, 2216, 2217): assert after[ra][1:] == before[r][1:] and NEG not in str(after[ra][0]), r
        else: assert after[ra] == before[r], r
    for n, r in enumerate((2210, 2211, 2212, 2213)):
        assert after[2218 + n][1:] == before[r][1:] and after[2218 + n][0] == [[('AID_FW_ライラー' if x == 'AID_ライラー' else x) for x in g] for g in before[r][0]]
    print(dst.split('/')[-4], 'asset rows', [after[2218 + n][0] for n in range(4)], [after[r][0] for r in range(2214, 2218)])
# ---------------- simple renames
for fn in ('Reliance.bin', 'Facility.bin', 'FacilityScene.bin', 'Situation.bin'):
    K = ld(fn); n = rename_strings(K, OLD, NEW); open(G + fn, 'wb').write(K.encode()); print(fn, 'renamed', n)
K = ld('Timeline_Com.bin'); n = rename_strings(K, 'ライラー', 'FW_ライラー', labels=False); open(G + 'Timeline_Com.bin', 'wb').write(K.encode()); print('Timeline_Com', n)
# ---------------- Hub row
shutil.copy(BK + 'Hub_000.bin', G + 'HubDispos/Hub_000.bin')
exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0])
rs, sl = CH; hits = 0
for l, nm in F.labels:
    try: lo2, c2, b2 = grp(nm)
    except Exception: continue
    for q in range(c2):
        r = b2 + rs * q
        if s(r + 40) == 'ライラー_FW':
            sc = get_scripts(r, sl); assert sc[1] == ('!キャラ配置済', ['ライラー']), sc
            F.ptr.pop(r + 32, None); F.set_ptr(r + 32, ('s', NEW)); set_scripts(r, sl, [sc[0], ('!キャラ配置済', ['FW_ライラー'])] + sc[2:]); hits += 1
assert hits == 1
open('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/HubDispos/Hub_000.bin', 'wb').write(F.encode())
print('hub row done')
