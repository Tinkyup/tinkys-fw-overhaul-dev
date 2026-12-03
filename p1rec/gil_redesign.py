"""Gilchris redesign (owner's wording):
 Royal Guard: unit and allies within 2 spaces take half damage when attacked, Trigger % = Def.
 King's Order: allies within 2 spaces act again, once per map.
 Tyrant's Command [Castle Knight]: +1 gambit use; after defeating a foe, acts again (Def %). (Hit-15 aura removed.)
 Armored Move at armour rank 3 (was Narrow Defense)."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin'); FI = {}
for j, f in enumerate(S.F): FI.setdefault(f[0], j)
SZ = {'string': 8, 'data': 16}
def copyfield(src, dst, j):
    f = S.F[j]; n = SZ.get(f[1], 16 if f[1].endswith(']') else {'u8': 1, 's8': 1, 'u16': 2, 's16': 2, 'int': 4, 'u32': 4, 'f32': 4}.get(f[1], 4))
    a, b = S.o(src) + f[3], S.o(dst) + f[3]
    for q in range(0, n, 8): S.K.ptr.pop(b + q, None)
    S.K.data[b:b + n] = S.K.data[a:a + n]
    for q in range(0, n, 8):
        if a + q in S.K.ptr: S.K.ptr[b + q] = S.K.ptr[a + q]; (S.K.slot_order.append(b + q) if b + q not in S.K.slot_order else None)
def body(src, dst):
    rs = S.t['rs']; a, b = S.o(src), S.o(dst)
    for sl in [x for x in S.K.ptr if b + 0x20 <= x < b + rs]: S.K.ptr.pop(sl)
    S.K.data[b + 0x20:b + rs] = S.K.data[a + 0x20:a + rs]
    for sl, v in list(S.K.ptr.items()):
        if a + 0x20 <= sl < a + rs:
            if b + sl - a not in S.K.slot_order: S.K.slot_order.append(b + sl - a)
            S.K.ptr[b + sl - a] = v
before = {k: [S.get(k, j) for j in range(len(S.F))] for k in S.rows if k}
# ---- Royal Guard
ALLY = 'SID_[e]FW_近衛[護]'
if ALLY not in S.rows: S.clone('SID_[e]FW_近衛[効果]', ALLY)
S = SK(G + 'Skill.bin') if False else S
S.nested(ALLY, 30, []); S.nested(ALLY, 31, []); S.num(ALLY, 140, 28); S.num(ALLY, 49, 1)
copyfield('SID_FW_近衛', ALLY, 154); copyfield('SID_FW_ucls_ギルキルス[h]', ALLY, 32)
S.nested('SID_[e]FW_近衛[効果]', 30, [])                       # the unit itself: always, Trigger % = Def
k = 'SID_FW_近衛'; S.num(k, 47, 2); S.strs(k, 120, [ALLY])     # allies within 2 spaces get the half-damage state
# ---- King's Order: area, allies within 2 spaces
k = 'SID_FW_王命'; src = 'SID_熱狂の歌'
S.num(k, 9, 4); S.num(k, 46, 0); S.num(k, 47, 0); S.num(k, 56, S.get(src, 56))
for j in (126, 127): copyfield(src, k, j)
S.num(k, 128, 1); S.num(k, 129, 2)
# ---- Tyrant's Command: shown row = gambit +1 (Aswan's row), act-again row kept, aura and the extra gambit row dropped
k = 'SID_FW_ucls_ギルキルス'; nm, hp = S.get(k, 0), S.get(k, 2)
body('SID_FW_ucls_アスワン', k); S.sptr(k, 0, nm); S.sptr(k, 2, hp); S.nested(k, 30, [['SID_[e]FW_job_フォートレス']])
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
fn = [f[0].replace('\n', ' ')[:10] for f in S.F]
for k in ('SID_FW_近衛', ALLY, 'SID_[e]FW_近衛[効果]', 'SID_FW_王命', 'SID_FW_ucls_ギルキルス', 'SID_[e]FW_ucls_ギルキルス'):
    print(k, {(j, fn[j]): S.get(k, j) for j in range(len(fn)) if S.get(k, j) not in (0, None, [], '', 1065353216) and j not in (22, 26, 45, 37, 40)})
ch = sorted({k for k in before if [S.get(k, j) for j in range(len(S.F))] != before[k]}); print('rows changed', ch)
# ---- Person: forced list
P = SK(G + 'Person.bin'); cur = P.get('PID_ギルキルス', 13); new = [x for x in cur if x != 'SID_[e]FW_ucls_ギルキルス[計]']
P.strs('PID_ギルキルス', 13, new); P.save(G + 'Person.bin'); print(SK(G + 'Person.bin').get('PID_ギルキルス', 13))
# ---- Growth: armour rank 3 -> Armored Move
K = IsFile(open(G + 'Growth.bin', 'rb').read()); sc = Schema(K); i = [x for x in sc.inst if x['name'] == '技能習得'][0]; t = sc.types[i['type']]; F = t['fields']; rs = t['rs']; lab = {n: l for l, n in K.labels}
def grp(lid):
    l = lab[lid]; return struct.unpack_from('<H', K.data, l + 0x12)[0], K.target(l + 0x20)[1]
c, b = grp('LID_カイ'); srcrow = next(b + rs * q for q in range(c) if cell(K, b + rs * q, F[3]) == 'SID_重装移動術')
c, b = grp('LID_ギルキルス'); dst = [b + rs * q for q in range(c) if cell(K, b + rs * q, F[1]) == 10 and cell(K, b + rs * q, F[2]) == 3]; assert len(dst) == 1 and cell(K, dst[0], F[3]) == 'SID_直前防御', cell(K, dst[0], F[3])
o = F[3][3]; K.data[dst[0] + o:dst[0] + o + 16] = K.data[srcrow + o:srcrow + o + 16]; K.ptr[dst[0] + o] = K.ptr[srcrow + o]
open(G + 'Growth.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Growth.bin', 'rb').read()); l = {n: l for l, n in K.labels}['LID_ギルキルス']; c = struct.unpack_from('<H', K.data, l + 0x12)[0]; b = K.target(l + 0x20)[1]
print([[cell(K, b + rs * q, f) for f in F][:4] for q in range(c) if cell(K, b + rs * q, F[1]) == 10])
# ---- text
TX = {'MSID_H_FW_RoyalGuard': ("Unit and allies within 2 spaces take half damage\nwhen attacked. Trigger % = Def.", "自身与周围2格内的我方受到攻击时，\n根据防守%几率发动。\n受到的伤害减半。"),
      'MSID_H_FW_KingsOrder': ("Allows allies within 2 spaces to act again.\n(Once per map.)", "使周围2格内的我方再次行动。\n（1张战斗地图中仅能使用1次）"),
      'MSID_H_FW_UCls_Gil': ("[Castle Knight] Grants +1 use to gambits. After\ndefeating a foe, allows unit to act again.\nTrigger % = Def.", "【要塞】计策的使用次数+1。打倒敌人后，\n根据防守%几率发动，可再次行动。")}
C = zstandard.ZstdCompressor()
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, tx in TX.items():
        i_ = M.labels[l]; old = M.texts[i_]; z = old.index(b'\0'); M.texts[i_] = tx[li].encode() + old[z:]
        assert max(len(x) for x in tx[li].split('\n')) <= (56 if li == 0 else 24), (l, tx[li])
    open(p, 'wb').write(C.compress(M.encode()))
    M, _ = msbtx.load(p); print(lang, [repr(M.texts[M.labels[l]].split(b'\0')[0].decode()) for l in TX])
