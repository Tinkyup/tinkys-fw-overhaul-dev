import struct, bisect
from isfile import IsFile
MAG = b'\x01\x12\x25\x20'
class Schema:
    def __init__(s, f: IsFile):
        s.f = f; d = f.data
        s.types = {}; s.inst = []
        o = d.find(MAG)
        while o >= 0:
            if o % 8 == 0 and (o + 8) in f.ptr and (o + 24) in f.ptr:
                name = f.target(o + 8)[1]; rs, nf = struct.unpack_from('<II', d, o + 16); fp = f.target(o + 24)[1]
                flds = []
                for k in range(nf):
                    fo = fp + 32 * k
                    fn = f.target(fo)[1]; ft = f.target(fo + 8)[1]; sz, off = struct.unpack_from('<II', d, fo + 24)
                    flds.append((fn, ft, sz, off))
                s.types[o] = dict(name=name, rs=rs, fields=flds)
            o = d.find(MAG, o + 1)
        for t, (k, v) in f.ptr.items():
            if k == 'd' and v in s.types and t >= 0x20 and (t - 0x20) % 8 == 0:
                io = t - 0x20
                if (io + 0x28) in f.ptr and f.ptr[io + 0x28][0] == 'd':
                    nm = f.target(io + 8)[1] if (io + 8) in f.ptr else None
                    cnt = struct.unpack_from('<H', d, io + 0x12)[0]
                    s.inst.append(dict(at=io, name=nm, count=cnt, type=v, rows=f.ptr[io + 0x28][1]))
        s.inst.sort(key=lambda i: i['at'])
        bounds = set(v for k, v in f.ptr.values() if k == 'd') | set(off for off, _ in f.labels) | set(s.types)
        for i in s.inst:
            rs = s.types[i['type']]['rs']
            bounds |= {i['rows'] + rs * r for r in range(i['count'] + 1)}; bounds.add(i['at'])
        bounds.add(len(d)); s.bounds = sorted(bounds)
        s.lab = f.label_at()
    def chunk_end(s, off):
        return s.bounds[bisect.bisect_right(s.bounds, off)]
    def canon_target(s, tgt, depth=0, slot=None):
        k, v = tgt
        if k == 's': return ('str', v)
        if v in s.lab: return ('lab', s.lab[v])
        if depth > 6: return ('blob@', v)
        end = None
        if slot is not None and slot >= 8:
            cnt, es = struct.unpack_from('<HH', s.f.data, slot - 8)
            if cnt * es > 0 and v + cnt * es <= len(s.f.data): end = v + cnt * es
        if end is None: end = s.chunk_end(v)
        return ('blob', s.canon_bytes(v, end, depth + 1))
    def canon_bytes(s, a, b, depth=0):
        out = []; x = a; f = s.f
        while x < b:
            if x in f.ptr:
                out.append(s.canon_target(f.target(x), depth, x)); x += 8
            else:
                out.append(bytes(f.data[x:x + 1])); x += 1
        # merge consecutive raw bytes
        res = []; buf = b''
        for o in out:
            if isinstance(o, bytes): buf += o
            else:
                if buf: res.append(buf); buf = b''
                res.append(o)
        if buf: res.append(buf)
        return tuple(res)
    def rows(s, inst):
        t = s.types[inst['type']]; rs = t['rs']; out = []
        for r in range(inst['count']):
            off = inst['rows'] + rs * r
            out.append((off, s.lab.get(off)))
        return out
    def row_canon(s, inst, off):
        t = s.types[inst['type']]; vals = {}
        for fn, ft, sz, fo in t['fields']:
            vals[fn] = s.canon_bytes(off + fo, off + fo + sz)
        return vals
