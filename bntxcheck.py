import struct, sys
sys.setrecursionlimit(10000)
def rlt_slots(x):
    r = struct.unpack_from('<I', x, 0x18)[0]; ns = struct.unpack_from('<I', x, r + 8)[0]
    secs = [struct.unpack_from('<QIIII', x, r + 0x10 + 0x18 * i) for i in range(ns)]
    ent = r + 0x10 + 0x18 * ns; slots = set()
    for _, pos, size, ei, ec in secs:
        for k in range(ei, ei + ec):
            off, cnt, oc, pc = struct.unpack_from('<IHBB', x, ent + 8 * k)
            o = off
            for _ in range(cnt):
                for _ in range(oc): slots.add(o); o += 8
                o += 8 * pc
    return slots
def check(x):
    q = lambda o: struct.unpack_from('<Q', x, o)[0]
    n = struct.unpack_from('<I', x, 0x24)[0]; ia = q(0x28); d = q(0x38)
    names = []
    for i in range(n):
        b = q(ia + 8 * i); assert x[b:b+4] == b'BRTI'
        no = q(b + 0x60); ln = struct.unpack_from('<H', x, no)[0]; names.append(x[no+2:no+2+ln])
        assert q(b + 0x68) == 0x20 and q(b + 0x70) == b + 0x2a0
    ents = [struct.unpack_from('<iHHQ', x, d + 8 + 16 * i) for i in range(n + 1)]
    def bit(v, k):
        i = k >> 3
        return 0 if i >= len(v) else (v[len(v) - 1 - i] >> (k & 7)) & 1
    found = 0
    for i, nm in enumerate(names):
        cur = 0; nxt = ents[0][1]
        while ents[cur][0] < ents[nxt][0]:
            cur = nxt; nxt = ents[nxt][2] if bit(nm, ents[nxt][0]) else ents[nxt][1]
        found += (nxt == i + 1)
    slots = rlt_slots(x)
    bad = [s for s in slots if not (0 < q(s) < len(x))]
    return dict(textures=n, dict_lookup_ok=found, rlt_slots=len(slots), bad_ptrs=len(bad), size_ok=struct.unpack_from('<I', x, 0x1c)[0] == len(x)), names
