"""Saves: Herald of the Games is now a learned ability (solel_herald_learn.py, Lv 1). Every record of PID_ソレル gets
SID_FW_Solel_herald in its learned pool (list 6) if it lacks it; nothing is equipped for the player. The old forced rows
(SID_[e]FW_Solel_herald, SID_[e]FW_disp_Solel) come from Person.bin and are not in saves; if a list holds them they are
dropped. usage: solel_herald_save.py [--dry] <save file>...  (in place; back the files up first)"""
import sys, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/work72')
import fefw_core as core
h = core.id_hash; PID = h('PID_ソレル'); NEW = h('SID_FW_Solel_herald'); OLD = {h('SID_[e]FW_Solel_herald'), h('SID_[e]FW_disp_Solel')}
dry = '--dry' in sys.argv
for fp in [a for a in sys.argv[1:] if a != '--dry']:
    try: raw = open(fp, 'rb').read(); p = bytearray(core.unpack(raw)); starts = core.SaveTree.read(p)._u_starts
    except Exception as e: print(os.path.basename(fp), 'not a save:', e); continue
    n = recs = 0
    for st in sorted(starts, reverse=True):
        f = core.SaveFile(p); u = f.unit_at(st)
        if u.person != PID: continue
        recs += 1
        for s in (6, 2):
            f = core.SaveFile(p); u = f.unit_at(st); ids = core.skill_list(f, u, s)
            new = [i for i in ids if i not in OLD]
            if s == 6 and NEW not in new: new.append(NEW)
            if new != ids: p = bytearray(core.with_skill_list(f, u, s, new)); n += 1
    if n and not dry:
        core.SaveTree.read(p); core.SaveFile(p).units(); open(fp, 'wb').write(core.pack(raw, p))
    print(os.path.basename(fp), 'solel records', recs, 'lists changed', n, '(dry)' if dry else '', flush=True)
