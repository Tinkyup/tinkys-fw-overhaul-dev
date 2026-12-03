import struct, sys
sys.path.insert(0, '/home/claude')
from isfile import IsFile
from isschema import Schema

class Merger:
    def __init__(s, dst: IsFile, src: IsFile):
        s.dst = dst; s.src = src
        s.memo = {}
        s.src_lab = src.label_at()
        s.extra_lab = {}          # label name -> dst offset (rows inserted, before labels added)
    def dst_label(s, name):
        if name in s.extra_lab: return s.extra_lab[name]
        off = s.dst.find_label(name)
        if off is None: raise KeyError('label missing in destination: ' + name)
        return off
    def copy_target(s, src_slot):
        """resolve the object a src pointer slot points to, as a dst target tuple"""
        k, v = s.src.target(src_slot)
        if k == 's': return ('s', v)
        if v in s.src_lab: return ('d', s.dst_label(s.src_lab[v]))
        if v in s.memo: return ('d', s.memo[v])
        cnt, es = struct.unpack_from('<HH', s.src.data, src_slot - 8)
        n = cnt * es
        if n <= 0 or v + n > len(s.src.data):
            raise ValueError('cannot size object at src %x (hdr %d x %d)' % (v, cnt, es))
        at = s.dst.append(bytes(s.src.data[v:v + n]))
        s.memo[v] = at
        s.copy_slots(v, at, n)
        return ('d', at)
    def copy_slots(s, src_at, dst_at, n):
        """copy pointer semantics for src[src_at:src_at+n] onto dst[dst_at:...] (bytes already copied)"""
        for t in [t for t in s.dst.ptr if dst_at <= t < dst_at + n]:
            s.dst.set_ptr(t, None)
        for t in sorted(p for p in s.src.ptr if src_at <= p < src_at + n):
            s.dst.set_ptr(dst_at + (t - src_at), s.copy_target(t))
        # zero-out raw pointer bytes that were not pointers in src (already copied as raw)
    def copy_bytes(s, src_at, dst_at, n):
        s.dst.data[dst_at:dst_at + n] = s.src.data[src_at:src_at + n]
        s.copy_slots(src_at, dst_at, n)
    def insert_rows(s, sheet, after_label, src_offsets, rs, at_index=None):
        """insert rows (src offsets) into dst sheet right after the row labelled after_label
        (or at row index at_index when given)"""
        sc = Schema(s.dst)
        inst = [i for i in sc.inst if i['name'] == sheet][0]
        if at_index is not None: idx = at_index
        elif after_label is None: idx = inst['count']
        else:
            pos = s.dst.find_label(after_label); idx = (pos - inst['rows']) // rs + 1
        at = inst['rows'] + rs * idx
        k = len(src_offsets)
        s.dst.insert(at, rs * k)
        # fix instance count (instance header may have moved)
        sc2 = Schema(s.dst)
        inst2 = [i for i in sc2.inst if i['name'] == sheet][0]
        struct.pack_into('<H', s.dst.data, inst2['at'] + 0x12, inst['count'] + k)
        new = []
        for j, so in enumerate(src_offsets):
            lab = s.src_lab.get(so)
            if lab: s.extra_lab[lab] = at + rs * j
            new.append((so, at + rs * j, lab))
        # labels: place new labels right after the predecessor label in list order
        if any(l for _, _, l in new):
            labs = s.dst.labels
            ins_pos = len(labs)
            for i, (off, name) in enumerate(labs):
                if off >= at: ins_pos = i; break
            for _, off, lab in reversed(new):
                if lab: labs.insert(ins_pos, [off, lab])
        for so, do, lab in new:
            s.copy_bytes(so, do, rs)
        # hidden row header: +0x10 u16 = the row's own position, +0x16 u16 = row id (keep unique)
        sc3 = Schema(s.dst); inst3 = [x for x in sc3.inst if x['name'] == sheet][0]
        ids = [struct.unpack_from('<H', s.dst.data, inst3['rows'] + rs * r + 0x16)[0] for r in range(inst3['count'])]
        nxt = max(ids[:idx] + ids[idx + k:]) + 1
        for j in range(k):
            o = inst3['rows'] + rs * (idx + j)
            struct.pack_into('<H', s.dst.data, o + 0x10, idx + j)
            struct.pack_into('<H', s.dst.data, o + 0x16, nxt + j)
        # rows after the insertion point move down: renumber their stored positions
        for r in range(idx + k, inst3['count']):
            struct.pack_into('<H', s.dst.data, inst3['rows'] + rs * r + 0x10, r)
        return [do for _, do, _ in new]
