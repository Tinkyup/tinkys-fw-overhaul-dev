import struct, zstandard
def raw(path):
    d=open(path,'rb').read()
    return zstandard.ZstdDecompressor().decompressobj().decompress(d) if path.endswith('.zst') else d
def sections(r):
    out=[];o=0x20
    while o<len(r):
        name=r[o:o+4].decode(); size=struct.unpack_from('<I',r,o+4)[0]
        out.append([name,bytes(r[o+0x10:o+0x10+size]),bytes(r[o+8:o+0x10])]); o+=0x10+size; o+=(-o)%16
    return out

def lbl_hash(name, nb):
    h = 0
    for c in name.encode('ascii'):
        h = (h * 0x492 + c) & 0xFFFFFFFF
    return h % nb

class Msbt:
    def __init__(s, r):
        s.head = bytearray(r[:0x20])
        s.secs = sections(r)
        S = {n: b for n, b, p in s.secs}
        lbl = S['LBL1']; s.nb = struct.unpack_from('<I', lbl, 0)[0]
        s.labels = {}; s.bucket_order = []
        for k in range(s.nb):
            c, o = struct.unpack_from('<II', lbl, 4 + 8 * k); at = o
            for _ in range(c):
                ln = lbl[at]; name = lbl[at + 1:at + 1 + ln].decode('ascii')
                idx = struct.unpack_from('<I', lbl, at + 1 + ln)[0]; at += 1 + ln + 4
                s.labels[name] = idx; s.bucket_order.append(name)
        txt = S['TXT2']; n = struct.unpack_from('<I', txt, 0)[0]
        offs = list(struct.unpack_from('<%dI' % n, txt, 4)) + [len(txt)]
        s.texts = [txt[offs[i]:offs[i + 1]] for i in range(n)]
        s.atr = None
        if 'ATR1' in S:
            a = S['ATR1']; cnt, es = struct.unpack_from('<II', a, 0)
            s.atr_es = es; base = 8 + cnt * es
            s.atr_recs = [bytearray(a[8 + i * es:8 + (i + 1) * es]) for i in range(cnt)]
            s.atr_tail = a[base:]
            # u32 fields that are offsets into the tail in every record
            pos = []
            for k in range(es - 3):
                if all(base <= struct.unpack_from('<I', r, k)[0] < len(a) for r in s.atr_recs): pos.append(k)
            # drop overlapping matches: keep positions spaced >= 4 greedily
            keep = []
            for k in pos:
                if not keep or k - keep[-1] >= 4: keep.append(k)
            s.atr_pos = keep; s.atr = True
        s.tsy = list(struct.unpack_from('<%dI' % (len(S['TSY1']) // 4), S['TSY1'], 0)) if 'TSY1' in S else None
        if 'AOCM' in S:
            a = S['AOCM']; c = struct.unpack_from('<H', a, 0)[0]; s.aocm = bytearray(a[2:2 + c]); s.aocm_tail = a[2 + c:]
        else: s.aocm = None
    def add(s, label, text_bytes, like_label):
        """append entry `label`; copy attribute/style/comment records from entry `like_label`"""
        assert label not in s.labels
        src = s.labels[like_label]; idx = len(s.texts)
        s.texts.append(text_bytes); s.labels[label] = idx; s.bucket_order.append(label)
        if s.atr: s.atr_recs.append(bytearray(s.atr_recs[src]))
        if s.tsy is not None: s.tsy.append(s.tsy[src])
        if s.aocm is not None: s.aocm.append(s.aocm[src])
    def encode(s):
        out = {}
        # LBL1
        buckets = [[] for _ in range(s.nb)]
        for name in s.bucket_order: buckets[lbl_hash(name, s.nb)].append(name)
        hdr = struct.pack('<I', s.nb); body = b''; off = 4 + 8 * s.nb
        for b in buckets:
            hdr += struct.pack('<II', len(b), off + len(body))
            for name in b:
                nm = name.encode('ascii'); body += bytes([len(nm)]) + nm + struct.pack('<I', s.labels[name])
        out['LBL1'] = hdr + body
        # TXT2
        n = len(s.texts); offs = []; o = 4 + 4 * n
        for t in s.texts: offs.append(o); o += len(t)
        out['TXT2'] = struct.pack('<I', n) + struct.pack('<%dI' % n, *offs) + b''.join(s.texts)
        if s.atr:
            cnt = len(s.atr_recs); es = s.atr_es; newbase = 8 + cnt * es
            recs = []
            for r in s.atr_recs:
                r = bytearray(r)
                for k in s.atr_pos:
                    v = struct.unpack_from('<I', r, k)[0]
                    struct.pack_into('<I', r, k, v + newbase - s._oldbase())
                recs.append(bytes(r))
            out['ATR1'] = struct.pack('<II', cnt, es) + b''.join(recs) + s.atr_tail
        if s.tsy is not None: out['TSY1'] = struct.pack('<%dI' % len(s.tsy), *s.tsy)
        if s.aocm is not None: out['AOCM'] = struct.pack('<H', len(s.aocm)) + bytes(s.aocm) + s.aocm_tail
        body = b''
        for name, data, pad in s.secs:
            d = out.get(name, data)
            sec = name.encode() + struct.pack('<I', len(d)) + pad + d
            sec += b'\xab' * ((-len(sec)) % 16)
            body += sec
        head = bytearray(s.head); struct.pack_into('<I', head, 0x12, 0x20 + len(body))
        return bytes(head) + body
    def _oldbase(s):
        return s._ob
def load(path):
    r = raw(path); m = Msbt(r)
    S = {n: b for n, b, p in m.secs}
    if m.atr:
        cnt, es = struct.unpack_from('<II', S['ATR1'], 0); m._ob = 8 + cnt * es
    return m, r
