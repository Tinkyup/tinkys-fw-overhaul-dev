"""Set every pair in every support table copy (79-unit layout, 3081 pairs) to 3200 points, the value maxed pairs hold.
usage: max_supports.py <save path> ..."""
import sys, struct
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
import fefw_core as core
exec(open('/home/claude/p1rec/save3/fs.py').read().split('def run(fn)')[0])
for path in sys.argv[1:]:
    raw = open(path, 'rb').read()
    try: p = bytearray(core.unpack(raw))
    except Exception: print(path.split('/')[-1], 'not a save'); continue
    cs = copies(p, 3081, NEW); ch = 0
    for at in cs:
        for k in range(3081):
            o = at + 2 + 4 + 12 * k
            if struct.unpack_from('<I', p, o)[0] != 3200: struct.pack_into('<I', p, o, 3200); ch += 1
    if cs:
        core.SaveTree.read(p); core.SaveFile(p).units(); open(path, 'wb').write(core.pack(raw, p))
    print(path.split('/')[-1], 'tables', len(cs), 'pairs raised', ch)
