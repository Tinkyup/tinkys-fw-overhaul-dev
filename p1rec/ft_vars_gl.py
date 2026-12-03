"""Gilchris / Lechner had no fast-travel variable (ファストトラベル_<name>), so the hub map and the People tab had no
marker for them (every other added unit has one; Maria's was added the same way). Two rows appended, copies of Maria's,
switching on once the character has been met. Lechner's profile also gets its fast-travel help line."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/work33')
from isfile import IsFile
from isschema import Schema
from dump import cell
from transplant import Merger
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = R + 'GameData/Variable.bin'
for nm in ('ギルキルス', 'レヒネル'):
    K = IsFile(open(P, 'rb').read()); S = Schema(K); i = [x for x in S.inst if x['name'] == '変数'][0]; t = S.types[i['type']]; F = t['fields']; fn = [f[0] for f in F]; rs = t['rs']
    names = [cell(K, i['rows'] + rs * r, F[0]) for r in range(i['count'])]
    if 'ファストトラベル_' + nm in names: continue
    src = i['rows'] + rs * names.index('ファストトラベル_マーナ')
    Merger(K, K).insert_rows('変数', None, [src], rs)
    S = Schema(K); i = [x for x in S.inst if x['name'] == '変数'][0]; a = i['rows'] + rs * (i['count'] - 1)
    assert cell(K, a, F[0]) == 'ファストトラベル_マーナ'
    K.set_ptr(a + F[0][3], ('s', 'ファストトラベル_' + nm))
    fd = F[fn.index('条件')]; outer = K.append(bytes(16)); inner = K.append(bytes(16)); K.set_ptr(inner, ('s', '面識_' + nm))
    struct.pack_into('<HH', K.data, outer, 1, 16); K.set_ptr(outer + 8, ('d', inner)); struct.pack_into('<HH', K.data, a + fd[3], 1, 16); K.set_ptr(a + fd[3] + 8, ('d', outer))
    open(P, 'wb').write(K.encode())
K = IsFile(open(P, 'rb').read()); S = Schema(K); i = [x for x in S.inst if x['name'] == '変数'][0]; t = S.types[i['type']]; F = t['fields']
for r in range(i['count'] - 3, i['count']):
    o = i['rows'] + t['rs'] * r; print([x for x in [cell(K, o, f) for f in F] if x not in (0, None, [], '')], struct.unpack_from('<HHHH', K.data, o + 0x10))
raw = open(P, 'rb').read(); s_, ds, n1, n2 = struct.unpack_from('<IIII', raw, 0); sl = struct.unpack_from('<%dQ' % n1, raw, 0x20 + ds); assert len(sl) == len(set(sl))
Pr = SK(R + 'GameData/Profile.bin'); PF = [f[0] for f in Pr.F]
Pr.sptr('PRF_レヒネル', PF.index('ファストトラベル紹介文'), 'MID_FT_CharacterHelp_Lec'); Pr.save(R + 'GameData/Profile.bin')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + f'Msg/{lang}/System_Facility.msbt.zst'; M, _ = msbtx.load(p); b = (("The Mad Dog, off his leash.", "挣脱了锁链的疯狗。")[li] + '\x00').encode()
    if 'MID_FT_CharacterHelp_Lec' in M.labels: M.texts[M.labels['MID_FT_CharacterHelp_Lec']] = b
    else: M.add('MID_FT_CharacterHelp_Lec', b, 'MID_FT_CharacterHelp_Tro')
    open(p, 'wb').write(C.compress(M.encode()))
