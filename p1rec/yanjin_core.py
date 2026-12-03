"""Yanjin: Ember Mark / + replaced by Unbroken Core / + (survive a fatal hit with 1 HP; Trigger % = Mag / 2, + = Mag).
Built from the survive effect in Kouka's class ability (効果 23). Learn list rows and the save copies switched over;
the Ember Mark rows stay in Skill.bin unused."""
import sys, struct, os, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/repo/fefw-editor')
import msbtx, fefw_core as core
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
S = SK(G + 'GameData/Skill.bin'); SN = [f[0] for f in S.F]
def clr(k, j):
    a = S.o(k) + S.F[j][3]; S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
for sid, plus in (('SID_FW_不壊の核', False), ('SID_FW_不壊の核＋', True)):
    if sid not in S.rows: S.clone('SID_[e]FW_ucls_コウカ', sid)
    assert S.get(sid, 38) == 23 and S.get(sid, 25) in (1005, 1002)
    S.sptr(sid, 0, 'MSID_FW_CoreP' if plus else 'MSID_FW_Core'); S.sptr(sid, 2, 'MSID_H_FW_CoreP' if plus else 'MSID_H_FW_Core'); clr(sid, 1); S.strs(sid, 3, [])
    S.num(sid, 8, 1); S.num(sid, 12, 2 if plus else 1); S.num(sid, 15, 210 if plus else 200); S.num(sid, 140, 15)
    S.num(sid, 23, 1016 if plus else 1017); S.num(sid, 24, 5); S.num(sid, 25, 1002)
    S.nested(sid, 30, []); S.nested(sid, 31, [] if plus else [['SID_FW_不壊の核＋']]); S.sptr(sid, 154, 'IconSkill_SID_悪運＋')
S.save(G + 'GameData/Skill.bin'); S = SK(G + 'GameData/Skill.bin')
for sid in ('SID_FW_不壊の核', 'SID_FW_不壊の核＋'): print(sid, [(SN[j], S.get(sid, j)) for j in range(len(SN)) if S.get(sid, j) not in (0, None, [], '', 0.0, 1065353216) and j not in (22, 26, 45)])
K = IsFile(open(G + 'GameData/Growth.bin', 'rb').read()); lab = {n: l for l, n in K.labels}
h = lab['LID_ガンシン']; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]; n = 0
for q in range(c):
    o = b + 72 * q; sk = K.pstr(K.ptr[o + 40][1])
    if sk in ('SID_FW_燼印', 'SID_FW_燼印＋'): K.set_ptr(o + 40, ('s', sk.replace('燼印', '不壊の核'))); n += 1
open(G + 'GameData/Growth.bin', 'wb').write(K.encode()); print('learn rows switched', n)
T = {'MSID_FW_Core': ('Unbroken Core', '不坏之核'), 'MSID_FW_CoreP': ('Unbroken Core+', '不坏之核＋'),
     'MSID_H_FW_Core': ("If damage would reduce unit's HP to 0, leaves\nunit with 1 HP. Trigger % = Mag ÷ 2.", 'HP将归0时，\n根据（魔力÷2）%几率发动。残留1HP。'),
     'MSID_H_FW_CoreP': ("If damage would reduce unit's HP to 0, leaves\nunit with 1 HP. Trigger % = Mag.", 'HP将归0时，\n根据魔力%几率发动。残留1HP。')}
C = zstandard.ZstdCompressor(level=19)
for lang, li in (('USen', 0), ('CNzh', 1)):
    p = G + f'Msg/{lang}/Skill.msbt.zst'; M, _ = msbtx.load(p)
    for l, t in T.items():
        bb = (t[li] + '\x00').encode()
        if l in M.labels: M.texts[M.labels[l]] = bb
        else: M.add(l, bb, 'MSID_H_FW_Ember' if '_H_' in l else 'MSID_FW_Ember')
    open(p, 'wb').write(C.compress(M.encode()))
# saves
H = core.id_hash; D = '/home/claude/p1rec/save_pair_out/'
REP = [(b'\x43' + struct.pack('<I', H('SID_FW_燼印＋')), b'\x43' + struct.pack('<I', H('SID_FW_不壊の核＋'))), (b'\x43' + struct.pack('<I', H('SID_FW_燼印')), b'\x43' + struct.pack('<I', H('SID_FW_不壊の核')))]
tot = 0; files = 0
for fn in sorted(os.listdir(D)):
    raw = open(D + fn, 'rb').read()
    try: p = bytearray(core.unpack(raw))
    except Exception: continue
    k = sum(p.count(a) for a, _ in REP)
    if not k: continue
    for a, bnew in REP: p = bytearray(bytes(p).replace(a, bnew))
    core.SaveTree.read(p); core.SaveFile(p).units()
    open(D + fn, 'wb').write(core.pack(raw, p)); tot += k; files += 1
print('saves', files, 'entries switched', tot)
