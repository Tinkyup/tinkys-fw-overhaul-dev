"""Orpheus in a save: every white spell of his learnset as a learned skill and as a spell in his items (all records).
usage: orpheus_white_save.py <save file>"""
import sys, struct, os
sys.path.insert(0, '/tmp'); sys.path.insert(0, '/home/claude/repo/fefw-editor')
import fefw_core as core
from lidlib import *
H = core.id_hash
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
_orig = core.SaveTree.splice
def _splice(self, owner, at, length, insert):
    try: return _orig(self, owner, at, length, insert)
    except core.SaveError: return _ns['splice_nocheck'](self, owner, at, length, insert)
core.SaveTree.splice = _splice
I = SK(G + 'Item.bin')
SP = [(r[3], S.get(r[3], 124)) for r in dump('LID_オルフェウス') if r[1] == 6 and r[0] == 0 and r[3] and isinstance(S.get(r[3], 124), str) and I.get(S.get(r[3], 124), 4) == 6]
assert len(SP) == 21, len(SP)
PID = H('PID_オルフェウス'); path = sys.argv[1]; raw = open(path, 'rb').read(); p = bytearray(core.unpack(raw)); log = []
for st in sorted(core.SaveTree.read(p)._u_starts, reverse=True):
    f = core.SaveFile(p); u = f.unit_at(st)
    if u.person != PID: continue
    l = list(core.skill_list(f, u, 6)); add = [H(s) for s, _ in SP if H(s) not in l]
    if add: p = bytearray(core.with_skill_list(f, u, 6, l + add))
    f = core.SaveFile(p); u = f.unit_at(st); its = list(core.unit_items(f, u)); have = {i.id for i in its}
    addi = [core.Item(H(it), b'', True) for _, it in SP if H(it) not in have]
    if addi: p = bytearray(core.with_items(f, u, [i for i in its if not i.magic] + [i for i in its if i.magic] + addi))
    f = core.SaveFile(p); u = f.unit_at(st); log.append((hex(st), 'skills +%d' % len(add), 'spells +%d' % len(addi), 'spells now', sum(1 for i in core.unit_items(f, u) if i.magic)))
core.SaveTree.read(p); core.SaveFile(p).units()
out = core.pack(raw, p)
if log: open(path, 'wb').write(out)
print(os.path.basename(path), core.hashes_match(out), log, flush=True)
