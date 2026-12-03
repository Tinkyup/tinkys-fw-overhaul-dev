"""Owner 2026-11-30 ("for AI - revert both"): enemies ran for the weakest unit across the map, past closer units.
Reverts, in the main packs:
1. AI pass 2's movement change AI_MV_NearestEnemy -> AI_MV_WeakEnemy (ai_changes2.json, field 移動) back to
   AI_MV_NearestEnemy. The turn-4 wake-up of the same pass stays.
2. AI pass 3's AIフラグ bit 2 (RejectPower0Attack, no 0-damage attacks): removed again wherever the pass added it
   (the old value did not have it). The captain who also got bit 4 (use healing items) keeps bit 4; the healing
   items stay.
The logs are rewritten so make_nodiff.py still matches (reverted cells dropped; flag cells keep only the bit-4 change).
Backups: bak_airevert/ (Dispos files as they were, both logs)."""
import sys, os, json, struct, shutil
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
GD = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Dispos/'; B = '/home/claude/p1rec/bak_airevert/'
L2 = '/home/claude/p1rec/ai_changes2.json'; L3 = '/home/claude/p1rec/ai_changes3.json'
first = not os.path.exists(B)
os.makedirs(B, exist_ok=True)
if first:
    shutil.copy(L2, B); shutil.copy(L3, B)
log2 = json.load(open(L2)); log3 = json.load(open(L3))
def todo():
    out = {}
    for f in log2:
        for c in f['changes']:
            if c.get('field') == '移動' and c['new'] == 'AI_MV_WeakEnemy': out.setdefault(f['file'], []).append(('mv', c))
    for f in log3:
        for c in f['changes']:
            if c.get('field') == 'AIフラグ' and (c['new'] & 2) and not (c['old'] & 2): out.setdefault(f['file'], []).append(('fl', c))
    return out
T = todo(); n = {'mv': 0, 'fl': 0}
for fn, cs in T.items():
    p = GD + fn
    if first: shutil.copy(p, B + fn)
    K = IsFile(open(p, 'rb').read()); S = Schema(K); t = S.types[S.inst[0]['type']]; F = {f[0]: f for f in t['fields']}
    lab = {(nm if isinstance(nm, str) else K.pstr(nm)): lo for lo, nm in K.labels}
    for kind, c in cs:
        fld = c['field']; o = K.target(lab[c['group']] + 0x20)[1] + t['rs'] * c['idx']
        assert cell(K, o, F['個人']) == c['pid'] and cell(K, o, F[fld]) == c['new'], (fn, c, cell(K, o, F[fld]))
        a = o + F[fld][3]
        if kind == 'mv': K.set_ptr(a, ('s', 'AI_MV_NearestEnemy')); c['_drop'] = True
        else:
            v = c['new'] & ~2; struct.pack_into('<I', K.data, a, v)
            if v == c['old']: c['_drop'] = True
            else: c['new'] = v
        n[kind] += 1
    open(p, 'wb').write(K.encode())
    K2 = IsFile(open(p, 'rb').read())
    for kind, c in cs:
        o = K2.target(lab[c['group']] + 0x20)[1] + t['rs'] * c['idx']
        assert cell(K2, o, F[c['field']]) == ('AI_MV_NearestEnemy' if kind == 'mv' else (c['old'] if c.get('_drop') else c['new'])), (fn, c)
for lg in (log2, log3):
    for f in lg: f['changes'] = [c for c in f['changes'] if not c.get('_drop')]
json.dump(log2, open(L2, 'w'), ensure_ascii=False, indent=0); json.dump(log3, open(L3, 'w'), ensure_ascii=False, indent=0)
print('reverted', n, 'files', len(T), '| left in logs:', sum(len(f['changes']) for f in log2), sum(len(f['changes']) for f in log3))
