"""Repair gesture fix (owner 2026-12-11: Orchel still plays the raised-hand gesture during Repair).
AB_342FA_W3_Dance (built by repair_forge.py) copied its event file's m_pUserData from the vanilla female map gesture
AB_999FA_W0_Command, whose first 32 bytes name another clip: 'AB_999MA_W0_Command' (vanilla female clips name their male
counterpart there, e.g. AB_380FA_W0_Dance -> 'AB_380MA_W0_Dance'). Repair's motion on Orchel (female Blacksmith) showed the
Command (raised-hand) gesture in every test, whatever the BMAP motion or code route; this clip is the only place that still
names Command. Fix: the name bytes become 'AB_342MA_W3_Dance' (the male forge clip, as vanilla female clips name their male
counterpart). The other 64 bytes, the curves and the signals are unchanged. AB_342MA_W3_Dance names no clip (left as is).
Not verified that the game reads this name (hypothesis from the data; test in game). Backup p1rec/bak_forgeud/ (first run),
idempotent, diffs against the backup.  usage: python3 repair_forge_userdata.py"""
import os, re, shutil, struct, sys, zstandard
sys.path.insert(0, '/home/claude/animtool')
from bfres import ext_files
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Animation/AB/342FA/W3/AB_342FA_W3_Dance.bfres.zst'
BK = '/home/claude/p1rec/bak_forgeud/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + os.path.basename(R)): shutil.copy(R, BK + os.path.basename(R))
NEW = b'AB_342MA_W3_Dance'
d = bytearray(zstandard.ZstdDecompressor().decompress(open(R, 'rb').read(), max_output_size=1 << 28))
slot, off, sz = next(x for x in ext_files(d) if b'm_duration' in d[x[1]:x[1] + x[2]])
t = bytes(d[off:off + sz]); room = sz
while off + room < len(d) and d[off + room] == 0: room += 1
m = re.search(rb'"m_pUserData":\[([^\]]*)\]', t); v = [int(x) for x in m.group(1).split(b',')]
assert len(v) == 96 and bytes(v[:32]).rstrip(b'\0') in (b'AB_999MA_W0_Command', NEW), bytes(v[:32])
v[:32] = list(NEW.ljust(32, b'\0'))
t2 = t[:m.start(1)] + b','.join(b'%d' % x for x in v) + t[m.end(1):]
assert len(t2) <= room, (len(t2), room)
d[off:off + room] = t2 + b'\0' * (room - len(t2)); struct.pack_into('<I', d, slot + 8, len(t2))
open(R, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
b0 = zstandard.ZstdDecompressor().decompress(open(BK + os.path.basename(R), 'rb').read(), max_output_size=1 << 28)
diff = [i for i in range(len(b0)) if b0[i] != d[i]]
print('size', len(b0), len(d), 'json', sz, '->', len(t2), 'room', room, 'bytes changed', len(diff),
      'range', (hex(diff[0]), hex(diff[-1])) if diff else None, 'name', bytes(v[:32]).rstrip(b'\0'))
