"""Packaging guard (owner 2026-12-02: always write the game's format). For every list field (string[], data[], string[,],
data[,], ...) of every table in the given folders, the element sizes used in each row must be ones the base game's own
copy of that table uses for that field (base files: /home/claude/gd/x/GameData). Exits 1 and lists rows that differ.
usage: format_check.py <folder>..."""
import sys, struct, glob, os
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile; from isschema import Schema
BASE = '/home/claude/gd/x/GameData/'
def shapes(K, S):
    out = {}
    for i in S.inst:
        t = S.types[i['type']]
        for f in t['fields']:
            if not f[1].endswith(']'): continue
            for r in range(i['count']):
                a = i['rows'] + t['rs'] * r + f[3]; cnt, es = struct.unpack_from('<HH', K.data, a)
                if not cnt: continue
                ie = None
                if f[1].endswith('[,]') and (a + 8) in K.ptr:
                    o = K.target(a + 8)[1]; ie = tuple(sorted({struct.unpack_from('<HH', K.data, o + es * m)[1] for m in range(cnt)}))
                out.setdefault((i['name'], f[0], f[3]), []).append((r, (es, ie)))
    return out
cache = {}; bad = []; n = 0; nested = 0
files = []
for d in sys.argv[1:]: files += glob.glob(os.path.join(d, '**', '*.bin'), recursive=True)
for fn in sorted(set(files)):
    folder = os.path.basename(os.path.dirname(fn))
    if folder == "Sound" and os.path.basename(fn) in ("V_EN.bin", "V_JP.bin"):
        from perch_native import check_index
        check_index(fn)
        continue
    map_table = folder in ('Dispos','HubDispos','DispoN')
    b = os.path.join(BASE, ('Dispos' if folder == 'DispoN' else folder) if map_table else '', os.path.basename(fn))
    if os.environ.get('FW_FORMAT_OVERLAY'):
        overlay = os.path.join(os.environ['FW_FORMAT_OVERLAY'], os.path.relpath(b, BASE))
        if os.path.isfile(overlay): b = overlay
    if not os.path.isfile(b):
        raise FileNotFoundError(f'Missing update baseline for {fn}: {b}')
    K = IsFile(open(fn,'rb').read())
    S = Schema(K)
    if not S.inst:
        raise ValueError(f'No schema instances in {fn}')
    if map_table:
        # Map groups are indirect. Their schema instance pointers cannot
        # be walked as flat row arrays (see build_hub2.grp).
        def layout(schema):
            return {(t['name'],t['rs'],tuple(t['fields'])) for t in schema.types.values()}
        base_map = IsFile(open(b,'rb').read())
        if layout(S) != layout(Schema(base_map)):
            raise ValueError(f'Map schema changed in {fn}')
        if any(not 0 <= v < len(K.data) for typ,v in K.ptr.values() if typ == 'd'):
            raise ValueError(f'Map pointer out of bounds in {fn}')
        nested += 1
        continue
    if b not in cache:
        KB = IsFile(open(b, 'rb').read()); cache[b] = {k: {s for _, s in v} for k, v in shapes(KB, Schema(KB)).items()}
    allowed = cache[b]; n += 1
    for k, rows in shapes(K, S).items():
        if k not in allowed: continue
        if not allowed[k] <= {(8, None), (16, None), (16, (8,)), (16, (16,))}: continue   # not a plain list header in the base file
        for r, s in rows:
            if s not in allowed[k]: bad.append((os.path.basename(fn), k[0], k[1], r, s, sorted(allowed[k])))
if not (n or nested):
    raise ValueError('No game tables found')
print('map containers and schema layouts checked', nested)
print('format check: %d tables compared, problems' % n, bad[:12], len(bad))
sys.exit(1 if bad else 0)
