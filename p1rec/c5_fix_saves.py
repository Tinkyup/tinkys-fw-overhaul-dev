"""Saves: the nine added units get a fifth equipped ability (their records were built with four of five slots filled),
and Myson's Sophist's Gaze leaves his learned list (it is a forced skill now). Every copy of each unit.
usage: c5_fix_saves.py <save>..."""
import sys, struct, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/work72')
import fefw_core as core
from sk import SK
H = core.id_hash
S = SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin')
FIFTH = {'イシエト': 'SID_格闘術の深奥', 'ガンシン': 'SID_白魔術の深奥', 'ギルキルス': 'SID_騎兵移動術＋', 'レヒネル': 'SID_剣術の深奥', 'シンラ': 'SID_白魔術の深奥',
         'チルネシュ': 'SID_歩行移動術＋', 'チェイエン': 'SID_歩行移動術＋', 'クレオブロス': 'SID_白魔術の深奥', 'ミュソン': 'SID_弓術の深奥'}
for v in FIFTH.values(): assert v in S.rows, v
PID = {H('PID_' + n): n for n in FIFTH}; SOPH = H('SID_FW_詭弁'); MYS = H('PID_ミュソン')
for path in sys.argv[1:]:
    raw = open(path, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveFile(p).units()
    except Exception as e: print(os.path.basename(path), 'skip', type(e).__name__); continue
    n5 = nm = 0
    for st in sorted(core.SaveTree.read(p)._u_starts, reverse=True):
        f = core.SaveFile(p); u = f.unit_at(st)
        if u.person not in PID: continue
        ab = list(core.skill_list(f, u, 2)); add = H(FIFTH[PID[u.person]])
        if len(ab) == 4 and add not in ab:
            p = bytearray(core.with_skill_list(f, u, 2, ab + [add])); n5 += 1; f = core.SaveFile(p); u = f.unit_at(st)
            ln = list(core.skill_list(f, u, 6))
            if add not in ln: p = bytearray(core.with_skill_list(f, u, 6, ln + [add])); f = core.SaveFile(p); u = f.unit_at(st)
        if u.person == MYS:
            ln = list(core.skill_list(f, u, 6))
            if SOPH in ln: p = bytearray(core.with_skill_list(f, u, 6, [x for x in ln if x != SOPH])); nm += 1
    core.SaveTree.read(p); core.SaveFile(p).units()
    if n5 or nm: open(path, 'wb').write(core.pack(raw, p))
    print(os.path.basename(path), 'fifth ability added', n5, 'Myson lists cleaned', nm, flush=True)
