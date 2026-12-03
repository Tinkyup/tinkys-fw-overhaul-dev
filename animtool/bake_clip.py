"""Write a mounted clip whose rider and mount animations are both fully baked (one float key per frame).

base file : any mounted clip of the target rig (rider FSKA 0 + mount FSKA 1 + event JSON); only its bone
            records, string table and layout are reused. Its name must have the same length as new_name.
rider/mount: {bone name: {target: [value per frame]}} for targets 0x04..0x28 (scale, translate, rotate xyz)
event_json : minified event JSON for the new clip (must fit in the base file's event-file room).
"""
import struct, re, sys, zstandard
sys.path.insert(0, '/home/claude/animtool')
from bfres import load, fskas, rlt, ext_files, u32, u64

BIT = {0x04: 6, 0x08: 7, 0x0c: 8, 0x20: 9, 0x24: 10, 0x28: 11, 0x10: 13, 0x14: 14, 0x18: 15}
ORDER = (0x04, 0x08, 0x0c, 0x20, 0x24, 0x28, 0x10, 0x14, 0x18)

def entry(S, seg_scale_comp):
    base = [S[0x04][0], S[0x08][0], S[0x0c][0], S[0x20][0], S[0x24][0], S[0x28][0], 1.0,
            S[0x10][0], S[0x14][0], S[0x18][0]]
    flags = 0x38; curves = []
    for t in ORDER:
        if max(S[t]) - min(S[t]) > 1e-5:
            flags |= 1 << BIT[t]; curves.append((t, S[t]))
    scale_one = all(abs(v - 1) < 1e-5 for t in (0x04, 0x08, 0x0c) for v in S[t])
    rot_zero = all(abs(v) < 1e-6 for t in (0x20, 0x24, 0x28) for v in S[t])
    tr_zero = all(abs(v) < 1e-6 for t in (0x10, 0x14, 0x18) for v in S[t])
    upper = seg_scale_comp | (6 if scale_one else 0) | (8 if rot_zero else 0) | (16 if tr_zero else 0)
    return dict(flags=flags | (upper << 23), base=base, curves=curves)

def build(base_path, out_path, old_name, new_name, rider, mount, event_json):
    assert len(old_name) == len(new_name)
    d = bytearray(load(base_path))
    FS = fskas(d)
    P = d.find(b'_STR'); assert P > 0
    blob = bytearray(); newptrs = []
    def alloc(data, align=8):
        while len(blob) % align: blob.append(0)
        a = P + len(blob); blob.extend(data); return a
    patches = {}; nframes = []
    for fs, src in ((FS[0], rider), (FS[1], mount)):
        n = None
        for b in fs.bones:
            S = src[b.name]
            n = len(S[0x20])
            e = entry(S, (b.flags >> 23) & 1)
            frames = [float(i) for i in range(n)]
            base_abs = alloc(struct.pack('<10f', *e['base']))
            recs = []
            for t, vals in e['curves']:
                f_abs = alloc(struct.pack('<%df' % n, *frames))
                co = []
                for i in range(n):
                    v0 = vals[i]; v1 = vals[i + 1] if i + 1 < n else vals[i]
                    co += [v0, v1 - v0, 0.0, 0.0]
                k_abs = alloc(struct.pack('<%df' % len(co), *co))
                rec = struct.pack('<QQHHIfffff', f_abs, k_abs, 0, n, t, 0.0, frames[-1], 1.0, 0.0, vals[-1] - vals[0])
                recs.append(rec + b'\0' * (0x30 - len(rec)))
            cabs = 0
            if recs:
                while len(blob) % 8: blob.append(0)
                cabs = P + len(blob)
                for rec in recs:
                    at = alloc(rec); newptrs += [at, at + 8]
            patches[b.o] = (cabs, base_abs, e['flags'], bytes([3, 6, len(recs), 7]))
        nframes.append(n - 1)
    while len(blob) % 0x100: blob.append(0)
    N = len(blob)
    rlt_off, secs, locs = rlt(d); exts = ext_files(d)
    for l in locs:
        v = u64(d, l)
        if v >= P: struct.pack_into('<Q', d, l, v + N)
    if u32(d, 0x10) >= P: struct.pack_into('<I', d, 0x10, u32(d, 0x10) + N)
    for o, (c, ba, fl, bg) in patches.items():
        struct.pack_into('<QQ', d, o + 8, c, ba); struct.pack_into('<I', d, o + 0x28, fl); d[o + 0x2c:o + 0x30] = bg
    nd = bytearray(bytes(d[:P]) + bytes(blob) + bytes(d[P:rlt_off]))
    for fs, fr in zip(fskas(nd)[:2], nframes):
        run = 0
        for b in fs.bones:
            struct.pack_into('<I', nd, b.o + 0x30, run); run += nd[b.o + 0x2e]
        struct.pack_into('<III', nd, fs.o + 0x40, fr, run, run * 4 * (((fr + 9) // 2) * 2))
    # event file
    room = secs[4]['size']
    for slot, off, sz in exts:
        off2 = off + N
        if b'm_duration' not in bytes(nd[off2:off2 + sz]): continue
        b = event_json.encode()
        if len(b) > room:          # grow the event file: it is the last block before the relocation table
            assert off2 + room == len(nd), (off2, room, len(nd))
            room = (len(b) + 0xff) & ~0xff
            del nd[off2:]; nd.extend(bytes(room))
        nd[off2:off2 + room] = b + b'\0' * (room - len(b)); struct.pack_into('<I', nd, slot + 8, len(b))
    secs[4]['size'] = room
    # names: rider, mount (FE->RE style letter 7), event file
    st = nd.find(b'_STR'); end = min(off for _, off, _ in exts) + N
    for a, bnew in ((old_name, new_name), (old_name[:6] + 'R' + old_name[7:], new_name[:6] + 'R' + new_name[7:])):
        ob, nb = a.encode(), bnew.encode(); i = nd.find(ob, st, end); hits = 0
        while i >= 0:
            nd[i:i + len(nb)] = nb; hits += 1; i = nd.find(ob, i + len(nb), end)
        assert hits, a
    newlocs = sorted(set([l + N if l >= P else l for l in locs] + newptrs))
    sec4 = secs[4]['off'] + N
    main = [l for l in newlocs if u64(nd, l) < sec4]; tail = [l for l in newlocs if u64(nd, l) >= sec4]
    def entries(ls):
        out = []; i = 0
        while i < len(ls):
            j = i
            while j + 1 < len(ls) and ls[j + 1] == ls[j] + 8 and j + 1 - i < 255: j += 1
            out.append(struct.pack('<IHBB', ls[i], 1, j - i + 1, 0)); i = j + 1
        return out
    e0 = entries(main); e4 = entries(tail); str_end = secs[0]['size'] + N
    R = bytearray(b'_RLT' + struct.pack('<II', len(nd), 5) + b'\0' * 4)
    for off, size, idx, cnt in [(0, str_end, 0, len(e0)), (str_end, 0, len(e0), 0), (str_end, 0, len(e0), 0),
                                (str_end, 0, len(e0), 0), (sec4, secs[4]['size'], len(e0), len(e4))]:
        R += struct.pack('<QIIII', 0, off, size, idx, cnt)
    for e in e0 + e4: R += e
    out = nd + R
    struct.pack_into('<I', out, 0x18, len(nd)); struct.pack_into('<I', out, 0x1c, len(out))
    struct.pack_into('<H', out, 0x16, (P + N) & 0xffff)
    open(out_path, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(out)))
    return dict(size=len(out), inserted=N, frames=nframes)
