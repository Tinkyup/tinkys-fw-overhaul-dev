"""Cleobulus's equipped ability list held Magic Command++ (魔法指揮＋＋), which is a command (種類 2), not an ability.
The game lists the real abilities and leaves the odd entry as a locked '--' slot. Here: it moves to her equipped arts
(in place of 剛撃, as other casters carry their command) and the ability slots are filled with real abilities."""
import sys, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/work72')
import fefw_core as core
from sk import SK
H = core.id_hash
S = SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'); T = {H(k): S.get(k, 8) for k in S.rows if k}
CMD = H('SID_魔法指揮＋＋'); FILL = [H('SID_白魔術の深奥'), H('SID_魔防の呪縛'), H('SID_魔防の大防御')]
for path in sys.argv[1:]:
    orig = open(path, 'rb').read(); p = bytearray(core.unpack(orig)); n = 0
    while True:
        f = core.SaveFile(p); hit = None
        for u in f.units():
            if u.person == H('PID_クレオブロス') and any(T.get(x) != 1 for x in u.skill_lists[1]): hit = u; break
        if hit is None: break
        u = hit; st = u.start; ab = [x for x in u.skill_lists[1] if T.get(x) == 1]; ln = list(u.skill_lists[5])
        for x in FILL:
            if len(ab) < 5 and x not in ab and x in ln: ab.append(x)
        p = bytearray(core.with_skill_list(f, u, 2, ab)); f = core.SaveFile(p); u = f.unit_at(st)
        arts = list(u.skill_lists[0])
        if CMD not in arts and CMD in ln and H('SID_剛撃') in arts:
            arts[arts.index(H('SID_剛撃'))] = CMD; p = bytearray(core.with_skill_list(f, u, 1, arts)); f = core.SaveFile(p); u = f.unit_at(st); p = bytearray(core.with_skill_list(f, u, 4, arts))
        n += 1; assert n < 300
    f = core.SaveFile(p); bad = [(u.person, x) for u in f.units() for li, w in ((0, 2), (1, 1)) for x in u.skill_lists[li] if T.get(x) != w]
    assert not bad, bad
    if n: core.SaveTree.read(p); open(path, 'wb').write(core.pack(orig, p))
    print(os.path.basename(path), 'unit copies fixed', n)
