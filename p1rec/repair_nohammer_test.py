"""TEMPORARY diagnostic (owner 2026-12-10 video 22-39-55: Repair shows no forge motion; Orhel no longer plays the Rod gesture, so
repair_gesture_code.py's HR now sends Repair to 0x7BAE60 with its 'Dance' motion). Question: does the hammer model rebuild of
repair_hammer_code.py's H1 stop the motion? This sets 0x7BAF18 back to the game's 'bl 0x76F150' (H1 off; H2 / H3 stay but only act
after H1 or during Repair's look request). Undo: run repair_hammer_code.py again (it rewrites its own records), then
skill_limit_code.py. Backup of the IPS before the first run: bak_nohammertest/before.ips."""
import os, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_nohammertest/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'before.ips'): shutil.copy(BP, BK + 'before.ips')
d = bytearray(open(BP, 'rb').read()); p = 5; A = 0x7baf18 + 0x100; hit = None
while d[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', d, p)
    if a <= A < a + n: hit = p + 6 + (A - a)
    p += 6 + n
assert hit is not None, 'no record at 0x7BAF18'
orig = 0x94000000 | (((0x76f150 - 0x7baf18) >> 2) & 0x3ffffff)
mem = open('/home/claude/exefs/main.mem', 'rb').read(); assert struct.unpack_from('<I', mem, 0x7baf18)[0] == orig
old = struct.unpack_from('<I', d, hit)[0]; struct.pack_into('<I', d, hit, orig); open(BP, 'wb').write(bytes(d))
print('0x7BAF18 %#010x -> %#010x' % (old, orig))
