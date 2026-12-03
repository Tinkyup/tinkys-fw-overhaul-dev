"""Units whose learned list lacks a personal skill their own skill list (LID) gives at or below their level.
With --fix the missing skill (highest tier reached) is put back into the learned list."""
import sys, struct, glob, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
import fefw_core as core
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
H = core.id_hash
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
S = SK(G + 'Skill.bin'); SH = {H(k): k for k in S.rows if k}
P = SK(G + 'Person.bin'); PH = {H(k): k for k in P.rows if k}
K = IsFile(open(G + 'Growth.bin', 'rb').read()); sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '技能習得'][0]; F = sc.types[inst['type']]['fields']
LID = {}
for r in range(inst['count']):
    a = inst['rows'] + 48 * r; c = struct.unpack_from('<H', K.data, a + 0x12)[0]
    LID[key(K, a)] = [[cell(K, K.target(a + 0x20)[1] + 72 * i, f) for f in F] for i in range(c)] if c else []
def want(pk, lv):
    out = {}
    for lid in P.get(pk, 12) or []:
        for row in LID.get(lid, []):
            if row[1] == 0 and row[2] == 0 and row[3] in S.rows and S.get(row[3], 8) == 10 and row[0] <= lv:
                nm = S.get(row[3], 0)
                if nm not in out or S.get(row[3], 12) > S.get(out[nm], 12): out[nm] = row[3]
    return out
fix = '--fix' in sys.argv
for path in [a for a in sys.argv[1:] if a != '--fix']:
    p = bytearray(core.unpack(open(path, 'rb').read())); f = core.SaveFile(p); rep = []; todo = {}
    for u in f.units():
        pk = PH.get(u.person)
        if not pk: continue
        have = {S.get(SH[x], 0) for x in u.skill_lists[5] if x in SH}
        miss = [k for nm, k in want(pk, p[u.start + 59]).items() if nm not in have]
        if miss: rep.append((pk[4:], [k[4:] for k in miss])); todo.setdefault(u.person, miss)
    if fix and todo:
        n = 0
        while True:
            f = core.SaveFile(p); hit = None
            for idx, u in enumerate(f.units()):
                add = [H(k) for k in todo.get(u.person, []) if H(k) not in u.skill_lists[5]]
                if add: hit = (idx, u, add); break
            if not hit: break
            idx, u, add = hit; p = bytearray(core.with_skill_list(f, u, 6, list(u.skill_lists[5]) + add)); n += 1; assert n < 400
        core.SaveTree.read(p); orig = open(path, "rb").read(); open(path, "wb").write(core.pack(orig, p))
        print(os.path.basename(path), 'units fixed', n, sorted(set(map(str, rep))))
    else: print(os.path.basename(path), sorted(set(map(str, rep))))
