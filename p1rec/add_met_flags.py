"""Saves: units added by save edit were never 'met', so the game's acquaintance flags 面識_<name> / 加入_<name> were
missing and their fast-travel entry (map marker, People tab) stayed off. For the nine units put into the saves by
editing, 面識_<name> (the fast-travel condition) and 加入_<name> (joined) are set to 1; every other unit's flags are left alone in the main flag map (where every other army unit has them).
usage: add_met_flags.py <save>..."""
import sys, struct, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/work72')
import fefw_core as core
from sk import SK
H = core.id_hash
P = SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin')
ADDED = ('イシエト', 'ガンシン', 'ギルキルス', 'レヒネル', 'シンラ', 'チルネシュ', 'チェイエン', 'クレオブロス', 'ミュソン', 'ヒョウシ', 'ダヤン', 'オルフェウス')   # put into saves by editing, never met
REC = {H('PID_' + n): n for n in ADDED}
ALLN = [k[4:] for k in P.rows if k and k.startswith('PID_') and P.get(k, 2)]
for path in sys.argv[1:]:
    raw = open(path, 'rb').read()
    try: p = bytearray(core.unpack(raw)); f = core.SaveFile(p); us = f.units()
    except Exception as e: print(os.path.basename(path), 'skip', type(e).__name__); continue
    names = sorted({REC[u.person] for u in us if u.person in REC}); added = []
    pl = f.payload; anchors = {H(pre + n) for n in ALLN for pre in ('面識_', '加入_')}
    fm = max(core.flag_maps(f), key=lambda m: sum(1 for fl in m.flags if fl.hash in anchors), default=None)
    if fm is not None and not any(fl.hash in anchors for fl in fm.flags): fm = None
    if fm is not None:
        have = {fl.hash for fl in fm.flags}
        new = [pre + n for n in names for pre in ('面識_', '加入_') if H(pre + n) not in have]
        if new:
            b_ = bytearray([pl[fm.start + 4]]) + struct.pack('<H', len(fm.flags) + len(new))
            for fl in fm.flags:
                st = fl.offset - 5 if fl.wide else fl.offset - 4; b_ += pl[st:st + (9 if fl.wide else 5)]
            for x in new: b_ += struct.pack('<I', H(x)) + b'\x01'
            p = bytearray(core.replace_content(f, fm.start, bytes(b_))); added = new
    core.SaveTree.read(p); core.SaveFile(p).units()
    if added: open(path, 'wb').write(core.pack(raw, p))
    print(os.path.basename(path), len(us), 'units; flags added', len(added), sorted({a.split('_', 1)[1] for a in added}), flush=True)
