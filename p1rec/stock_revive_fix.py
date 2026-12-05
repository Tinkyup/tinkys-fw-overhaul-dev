"""Boss extra HP stock (Elite Enemies NG+ +1, p1rec/boss_stock.json) cleared the map one pip early (owner 2026-12-05:
Benditz SC11_06). Base-game map scripts SC11_06 / SC11_11 / SC13_12 register
  EventEntryReviveAfter("StockDamageEvent", <boss>, Force_Enemy, "condition_Revive", <boss>)
and StockDamageEvent gives the boss SID_不死身_自動削除 (Undying); the map's BattleComplete "condition_Clear" (boss on the
map with HP 0) then ends the map at the next lethal hit. No script defines condition_Revive, but each defines the unused
condition_DraRevive = boss on the map and UnitGetHpStock == 0 (the form SC30_01 uses for Lin / Januarius with the same
5-argument call). With the base game's single stock both are the same; with more stock only the last revive should
give Undying. Fix: the condition string "condition_Revive" -> "condition_DraRevive" (one string constant per file).
Source: the game's own script (update romfs; the mod ships none of these maps). Output: Mods/romfs/Script/bmap/<map>.bin.zst.
Idempotent (always rebuilt from the game's file). In-place byte patch (asf.py cannot write modules with enums): the
literal is stored once inline (compact length byte 2*len, then the text), so its length byte and text are replaced and
the header body length (+8) grows by 3; later strings are referenced by index, not offset. Checks: the string is used
exactly once, as the condition of the ReviveAfter registration whose handler is StockDamageEvent; the condition
function exists and tests UnitGetHpStock == 0; the output re-loads (asf2) with every function, its bytecode and every
other table equal to the source, and only that one string constant changed."""
import sys, os, copy
sys.path.insert(0, '/home/claude/asf'); sys.path.insert(0, '/home/claude/asf')
import zstandard, struct, asf2, dis3
SRC = '/mnt/user-data/uploads/131072/romfs/Script/bmap/'
DST = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Script/bmap/'
TMP = '/home/claude/p1rec/bak_stockrevive/'; os.makedirs(TMP, exist_ok=True)
MAPS = ['SC11_06', 'SC11_11', 'SC13_12']
OLD, NEW = b'condition_Revive', b'condition_DraRevive'
D = zstandard.ZstdDecompressor(); C = zstandard.ZstdCompressor(level=19)
def norm(v):   # asf2 keeps the raw file and each instruction's byte position, which shift after the longer string
    if isinstance(v, tuple) and v and v[0] == '@': return '@'
    if isinstance(v, (list, tuple)): return type(v)(norm(x) for x in v)
    if isinstance(v, dict): return {k: norm(x) for k, x in v.items()}
    return v
def strip(m):
    return {k: norm(v) for k, v in m.items() if k not in ('hdr', 'tail', 'raw')}
for mp in MAPS:
    raw = D.decompress(open(SRC + mp + '.bin.zst', 'rb').read(), max_output_size=1 << 25)
    p = TMP + mp + '.orig.bin'; open(p, 'wb').write(raw)
    assert struct.unpack_from('<I', raw, 8)[0] == len(raw) - asf2.HDR, mp
    assert raw.count(OLD) == 1, mp
    i = raw.index(OLD); assert raw[i - 1] == 2 * len(OLD), mp
    m2 = asf2.load(p)
    f = [f for f in m2['funcs'] if f and f['name'] == NEW]; assert len(f) == 1, mp
    L = []; dis3.dis(m2, f[0], out=L.append); t = '\n'.join(L)
    assert 'UnitGetHpStock' in t and 'CMPIi      [16, 0]' in t and 'UnitExistOnMap' in t, mp
    uses = []
    for g in m2['funcs']:
        if not g or 'bc' not in g: continue
        L = []; dis3.dis(m2, g, out=L.append)
        for k, l in enumerate(L):
            if '"condition_Revive"' in l: uses.append(L[k:k + 40])
    assert len(uses) == 1, (mp, len(uses))
    tail = '\n'.join(uses[0]); assert '"StockDamageEvent"' in tail and 'EventEntryReviveAfter' in tail, mp
    out = bytearray(raw[:i - 1] + bytes([2 * len(NEW)]) + NEW + raw[i + len(OLD):])
    struct.pack_into('<I', out, 8, len(out) - asf2.HDR); out = bytes(out)
    q = TMP + mp + '.new.bin'; open(q, 'wb').write(out)
    n2 = asf2.load(q)
    a_, b_ = strip(m2), strip(n2); assert a_.keys() == b_.keys(), mp
    for k in a_:
        if k == 'ustrings':
            diff = [j for j, (x, y) in enumerate(zip(a_[k], b_[k])) if x != y]
            assert len(a_[k]) == len(b_[k]) and len(diff) == 1 and a_[k][diff[0]] == OLD and b_[k][diff[0]] == NEW, (mp, diff)
        elif a_[k] != b_[k]:
            raise AssertionError((mp, k))
    L = []
    for g in n2['funcs']:
        if g and 'bc' in g: dis3.dis(n2, g, out=L.append)
    assert sum('"condition_DraRevive"' in l for l in L) == 1 and not any('"condition_Revive"' in l for l in L), mp
    open(DST + mp + '.bin.zst', 'wb').write(C.compress(out))
    assert D.decompress(open(DST + mp + '.bin.zst', 'rb').read(), max_output_size=1 << 25) == out
    print(mp, '%s -> %s at %#x' % (OLD.decode(), NEW.decode(), i), len(raw), '->', len(out))
