"""Write vertex positions back into a bfres (Blender pass, owner 2026-12-09: "blender a model so its cape and cloth do not clip with
anything"). Positions stay where the game stores them (attribute _p0, float32 x3 [0x518] or half x4 [0x515]), in place: no size or
offset changes, so the file layout, LODs (same vertex buffer) and every pointer stay as they are."""
import sys, struct, numpy as np
sys.path.insert(0, '/home/claude/p1rec')
import bfresw as B
Q = lambda d, o: struct.unpack_from('<Q', d, o)[0]; I = lambda d, o: struct.unpack_from('<I', d, o)[0]; H = lambda d, o: struct.unpack_from('<H', d, o)[0]
def pos_slots(d):
    """{shape name: (fmt, byte offset of vertex 0's position, stride, vertex count)}"""
    rlt, secs = B.bfres_check(d); base = Q(d, Q(d, 0xb0) + 8); md = Q(d, 0x28); sa = Q(d, md + 0x28); ns = H(d, md + 0x6a); out = {}
    for si in range(ns):
        o = sa + 0x60 * si; name = B.sstr(d, Q(d, o + 8)).decode(); v = Q(d, o + 0x10)
        aa = Q(d, v + 8); stride_arr = Q(d, v + 0x38); bufoff = I(d, v + 0x48); na, nb = d[v + 0x4c], d[v + 0x4d]; nv = I(d, v + 0x50); size_arr = Q(d, v + 0x30)
        sizes = [I(d, size_arr + 0x10 * k) for k in range(nb)]; strides = [I(d, stride_arr + 0x10 * k) for k in range(nb)]; starts = []; p = base + bufoff
        for k in range(nb): starts.append(p); p += sizes[k]; p = (p + 7) & ~7
        for k in range(na):
            a = aa + 0x10 * k
            if B.sstr(d, Q(d, a)) == b'_p0':
                fmt = struct.unpack_from('>H', d, a + 8)[0]; bi = d[a + 0x0e]; out[name] = (fmt, starts[bi] + H(d, a + 0x0c), strides[bi], nv)
    return out
def get_pos(d, slot):
    fmt, o, st, nv = slot; r = np.frombuffer(bytes(d[o:o + st * (nv - 1) + 12]) + bytes(st), np.uint8)[:st * nv].reshape(nv, st)
    if fmt == 0x518: return np.frombuffer(np.ascontiguousarray(r[:, :12]).tobytes(), '<f4').reshape(nv, 3).astype(float)
    assert fmt == 0x515, hex(fmt); return np.frombuffer(np.ascontiguousarray(r[:, :6]).tobytes(), '<f2').reshape(nv, 3).astype(float)
def set_pos(d, slot, P, idx=None):
    fmt, o, st, nv = slot; idx = range(nv) if idx is None else idx
    for i in idx:
        if fmt == 0x518: struct.pack_into('<3f', d, o + st * i, *P[i])
        else: d[o + st * i:o + st * i + 6] = np.array(P[i], '<f2').tobytes()


