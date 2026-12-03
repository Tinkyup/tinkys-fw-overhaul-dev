"""Editable model of the game's relocatable .bin tables (header, data, pointer slots, labels, string pool)."""
import struct, bisect

class IsFile:
    def __init__(s, raw):
        raw = bytes(raw)
        size, dsize, np1, np2 = struct.unpack_from('<IIII', raw, 0)
        assert size == len(raw), 'size mismatch'
        s.head = raw[0x10:0x20]
        s.data = bytearray(raw[0x20:0x20 + dsize])
        o = 0x20 + dsize
        slots = struct.unpack_from('<%dQ' % np1, raw, o); o += 8 * np1
        labs = [struct.unpack_from('<II', raw, o + 8 * k) for k in range(np2)]; o += 8 * np2
        s.pool = bytearray(raw[o:])
        poolbase = o - 0x20                      # pointer value of pool[0]
        s.slot_order = list(slots)
        s.ptr = {}                               # slot offset -> ('d', data offset) | ('s', pool offset)
        for t in slots:
            v = struct.unpack_from('<Q', s.data, t)[0]
            s.ptr[t] = ('s', v - poolbase) if v >= poolbase else ('d', v)
        s.labels = [[off, s.pstr(n)] for off, n in labs]
        s._pool_index = None
    # --- strings
    def pstr(s, n):
        e = s.pool.index(b'\0', n); return s.pool[n:e].decode('utf-8')
    def intern(s, text):
        if s._pool_index is None:
            s._pool_index = {}
            i = 0
            while i < len(s.pool):
                e = s.pool.index(b'\0', i)
                s._pool_index.setdefault(s.pool[i:e].decode('utf-8', 'replace'), i); i = e + 1
        if text in s._pool_index: return s._pool_index[text]
        n = len(s.pool); s.pool += text.encode('utf-8') + b'\0'; s._pool_index[text] = n; return n
    def target(s, slot):
        k, v = s.ptr[slot]
        return ('s', s.pstr(v)) if k == 's' else ('d', v)
    def set_ptr(s, slot, tgt):
        """tgt: None, ('s', text) or ('d', data offset)"""
        if tgt is None:
            s.ptr.pop(slot, None); struct.pack_into('<Q', s.data, slot, 0); return
        if tgt[0] == 's': s.ptr[slot] = ('s', s.intern(tgt[1]))
        else: s.ptr[slot] = ('d', tgt[1])
    # --- structural edits
    def insert(s, at, nbytes):
        """open a gap of nbytes at data offset `at`; everything at/after `at` moves"""
        s.data[at:at] = bytes(nbytes)
        mv = lambda x: x + nbytes if x >= at else x
        s.ptr = {mv(t): (k, mv(v) if k == 'd' else v) for t, (k, v) in s.ptr.items()}
        s.slot_order = [mv(t) for t in s.slot_order]
        for l in s.labels: l[0] = mv(l[0])
    def append(s, blob, align=8):
        pad = (-len(s.data)) % align
        s.data += bytes(pad); at = len(s.data); s.data += blob; return at
    def label_at(s):
        return {off: name for off, name in s.labels}
    def find_label(s, name):
        for off, n in s.labels:
            if n == name: return off
        return None
    # --- encode
    def encode(s, keep_order=True):
        if len(s.data) % 8: s.data += bytes((-len(s.data)) % 8)   # game needs an 8-aligned data section
        dsize = len(s.data)
        live = set(s.ptr)
        slots = list(dict.fromkeys(t for t in s.slot_order if t in live))   # a slot listed twice would be relocated twice
        seen = set(slots)
        slots += sorted(t for t in live if t not in seen)
        labs = s.labels
        poolbase = dsize + 8 * len(slots) + 8 * len(labs)
        data = bytearray(s.data)
        for t in slots:
            k, v = s.ptr[t]
            struct.pack_into('<Q', data, t, v + poolbase if k == 's' else v)
        lab_bytes = b''.join(struct.pack('<II', off, s.intern(name)) for off, name in labs)
        poolbase = dsize + 8 * len(slots) + 8 * len(labs)   # intern above may grow pool only
        for t in slots:
            k, v = s.ptr[t]
            if k == 's': struct.pack_into('<Q', data, t, v + poolbase)
        body = bytes(data) + b''.join(struct.pack('<Q', t) for t in slots) + lab_bytes + bytes(s.pool)
        size = 0x20 + len(body)
        return struct.pack('<IIII', size, dsize, len(slots), len(labs)) + s.head + body
