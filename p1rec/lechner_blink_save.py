"""Saves: Lechner's learned SID_瞬転 -> SID_FW_瞬転_習得 (learned pool list 6 and equipped list 2), every copy of him.
usage: lechner_blink_save.py <save file>..."""
import sys, struct, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/work72')
import fefw_core as core
h = core.id_hash; PID = h('PID_レヒネル'); OLD = h('SID_瞬転'); NEW = h('SID_FW_瞬転_習得')
for fp in sys.argv[1:]:
    raw = open(fp, 'rb').read(); p = bytearray(core.unpack(raw)); n = 0; recs = 0
    for st in sorted(core.SaveTree.read(p)._u_starts, reverse=True):
        f = core.SaveFile(p); u = f.unit_at(st)
        if u.person != PID: continue
        recs += 1
        for s in (6, 2):
            f = core.SaveFile(p); u = f.unit_at(st); ids = core.skill_list(f, u, s)
            if OLD in ids:
                new = [NEW if i == OLD else i for i in ids]; p = bytearray(core.with_skill_list(f, u, s, new)); n += 1
    if n:
        core.SaveTree.read(p); core.SaveFile(p).units(); open(fp, 'wb').write(core.pack(raw, p))
    print(os.path.basename(fp), 'lechner records', recs, 'lists changed', n, flush=True)
