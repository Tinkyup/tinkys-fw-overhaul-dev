"""Baozi -> War Monk in a save: every Baozi record (army and clear rosters) gets class JID_バトルモンク, gauntlet arts,
abilities and items. usage: baozi_monk_save.py <save file>"""
import sys, struct, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/lord195'); sys.path.insert(0, '/home/claude/work160')
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/save143'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
import fefw_core as core
from sk import SK
from isfile import IsFile
H = core.id_hash
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
_orig = core.SaveTree.splice; NOCHECK = []
def _splice(self, owner, at, length, insert):
    try: return _orig(self, owner, at, length, insert)
    except core.SaveError: NOCHECK.append(at); return _ns['splice_nocheck'](self, owner, at, length, insert)
core.SaveTree.splice = _splice
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
I = SK(G + 'Item.bin'); S = SK(G + 'Skill.bin')
K = IsFile(open(G + 'Growth.bin', 'rb').read()); lab = {n: l for l, n in K.labels}
def lid(L):
    h = lab[L]; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
    return [K.pstr(K.ptr[b + 72 * q + 40][1]) for q in range(c)]
JOB = 'JID_バトルモンク'; PID = H('PID_ヒョウシ')
ARTS = ['SID_バックブロー', 'SID_剃刀鉄拳', 'SID_暗殺拳', 'SID_ブロー＆ヒール']
ABIL = ['SID_格闘術の深奥', 'SID_白魔術の深奥', 'SID_FW_奇手＋', 'SID_歩行移動術＋', 'SID_優位戦闘術']
WEAP = ['IID_銀の籠手＋３', 'IID_調合薬']
assert all(S.get(x, 8) == 2 for x in ARTS) and all(S.get(x, 8) == 1 for x in ABIL)
for x in WEAP: assert x in I.rows
L = lid('LID_ヒョウシ')
SPELLS = [S.get(x, 124) for x in L if x in S.rows and isinstance(S.get(x, 124), str) and S.get(x, 124) in I.rows and I.get(S.get(x, 124), 4) in (6,)]
path = sys.argv[1]; fn = os.path.basename(path)
raw = open(path, 'rb').read(); p = bytearray(core.unpack(raw)); log = []
starts = [st for st in sorted(core.SaveTree.read(p)._u_starts, reverse=True) if core.SaveFile(p).unit_at(st).person == PID]
for st in starts:
    def U():
        f = core.SaveFile(p); return f, f.unit_at(st)
    f, u = U(); before = (u.klass == H(JOB))
    cl = list(u.classes)
    if H(JOB) not in {x[0] for x in cl}:
        u2 = core.SaveUnit.read(f, st); p = bytearray(core.with_lists(f, u2, u2.masteries, cl + [(H(JOB), 254, 4)])); log.append('class entry added')
    struct.pack_into('<I', p, st + 14, H(JOB))
    f, u = U(); g = core.gear(f, u)
    if g and (g.legion or g.ride):
        p = bytearray(core.with_gear(f, u, g, None, None)); log.append('mount removed')
    f, u = U(); cur = list(core.skill_list(f, u, 6)); arts = [H(x) for x in ARTS]; abil = [H(x) for x in ABIL]
    learned = cur + [x for x in arts + abil if x not in cur]
    for idx, new in ((6, learned), (1, arts), (4, arts), (2, abil)):
        f, u = U(); p = bytearray(core.with_skill_list(f, u, idx, new))
    f, u = U(); items = [core.Item(H(w)) for w in WEAP] + [core.Item(H(sp), b'', True) for sp in SPELLS]
    p = bytearray(core.with_items(f, u, items))
    f, u = U(); log.append((hex(st), 'was monk', before, 'class ok', u.klass == H(JOB), 'items', len(core.unit_items(f, u)), 'spells', len(SPELLS), 'lvl', p[st + 59]))
core.SaveTree.read(p); core.SaveFile(p).units()
open(path, 'wb').write(core.pack(raw, p))
print(fn, len(starts), log, 'nocheck' if NOCHECK else '', flush=True)
