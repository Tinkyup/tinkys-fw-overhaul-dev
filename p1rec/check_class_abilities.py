"""Packaging guard: every character-attached class ability (SID_*ucls_* in Person 強制スキル) must (1) carry 表示 bit 15,
(2) have a class marker SID_[e]FW_job_* as its first 必要スキル that some Job carries, (3) have a skill number (row header +0x16) below the highest one in the
person's 除外スキル list (the pad row), otherwise the code patch cannot take it off on reclass."""
import sys
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
from sk import SK
G = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out143/04007EF01F8AE000/Mods/romfs') + '/GameData/'
S = SK(G + 'Skill.bin'); P = SK(G + 'Person.bin'); J = SK(G + 'Job.bin')
import struct
order = list(S.rows); idx = {k: struct.unpack_from('<H', S.K.data, S.o(k) + 0x16)[0] for k in order if k}   # the game's skill number
assert order[-1] == 'SID_[e]FW_zz_exclpad' and idx[order[-1]] == max(idx.values()), order[-1]
D = [n for n, f in enumerate(S.F) if f[0] == '表示'][0]
carried = {s for j in J.rows if j for s in (J.get(j, 14) or [])}
bad = []; n = 0
for p in P.rows:
    if not p: continue
    ex = P.get(p, 14) or []
    for r in P.get(p, 13) or []:
        if 'ucls_' not in r: continue
        n += 1; req = S.get(r, 30); first = req[0][0] if req and req[0] else None
        if not (S.get(r, D) >> 15) & 1: bad.append((p, r, 'bit 15'))
        if first and first.startswith('SID_[e]FW_job_') and first not in carried: bad.append((p, r, 'marker on no job'))
        if not ex or max(idx[e] for e in ex) < idx[r]: bad.append((p, r, 'above exclusion range'))
print('class ability rows checked', n, 'problems', bad)
sys.exit(1 if bad else 0)
