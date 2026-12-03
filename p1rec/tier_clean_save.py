"""Baozi / Dyan / Orpheus: drop the base tier of their level skill from the learned and equipped lists when the + tier
is there (the owner's own save listed both). usage: tier_clean_save.py <save file>"""
import sys, struct, os
sys.path.insert(0, '/home/claude/repo/fefw-editor')
import fefw_core as core
H = core.id_hash
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
_orig = core.SaveTree.splice
def _splice(self, owner, at, length, insert):
    try: return _orig(self, owner, at, length, insert)
    except core.SaveError: return _ns['splice_nocheck'](self, owner, at, length, insert)
core.SaveTree.splice = _splice
PAIRS = {H('PID_ヒョウシ'): ('SID_FW_奇手', 'SID_FW_奇手＋'), H('PID_ダヤン'): ('SID_FW_断筋', 'SID_FW_断筋＋'), H('PID_オルフェウス'): ('SID_FW_王鍵', 'SID_FW_王鍵＋')}
path = sys.argv[1]; raw = open(path, 'rb').read(); p = bytearray(core.unpack(raw)); log = []
for st in sorted(core.SaveTree.read(p)._u_starts, reverse=True):
    f = core.SaveFile(p); u = f.unit_at(st)
    if u.person not in PAIRS: continue
    base, plus = (H(x) for x in PAIRS[u.person])
    for idx in (6, 2):
        f = core.SaveFile(p); u = f.unit_at(st); l = list(core.skill_list(f, u, idx))
        if base in l and plus in l:
            p = bytearray(core.with_skill_list(f, u, idx, [x for x in l if x != base])); log.append((hex(st), idx))
core.SaveTree.read(p); core.SaveFile(p).units()
if log: open(path, 'wb').write(core.pack(raw, p))
print(os.path.basename(path), 'base tiers removed', log, flush=True)
