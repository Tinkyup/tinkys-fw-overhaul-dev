"""nn::util::ResDic (Switch BFRES dictionary): read, and rebuild the tree for a list of keys."""
import struct
def read(d, o):
    assert d[o:o + 4] in (b'_DIC', bytes(4)), d[o:o + 4]
    n = struct.unpack_from('<i', d, o + 4)[0]; nodes = []
    for k in range(n + 1):
        ref, l, r, name = struct.unpack_from('<IHHQ', d, o + 8 + 16 * k)
        ln = struct.unpack_from('<H', d, name)[0]; nodes.append((ref, l, r, bytes(d[name + 2:name + 2 + ln]).decode('utf8'), name))
    return nodes
def _bit(n, b): return (n >> (b & 0xffffffff)) & 1 if b >= 0 else 0
def _first1(n): return (n & -n).bit_length() - 1
def _mismatch(a, b):
    x = a ^ b; return _first1(x) if x else -1
class _N:
    def __init__(s, data, bit, parent): s.data, s.bit, s.parent, s.child = data, bit, parent, [s, s]
def build(keys):
    root = _N(0, -1, None); root.parent = root; order = [root]
    def search(data):
        if root.child[0] is root: return root
        node = root.child[0]
        while True:
            prev = node; node = node.child[_bit(data, node.bit)]
            if node.bit <= prev.bit: break
        return prev
    for key in keys:
        data = int.from_bytes(key.encode('utf8'), 'big'); cur = search(data)
        bi = _mismatch(cur.data, data)
        while bi < cur.parent.bit: cur = cur.parent
        if bi < cur.bit:
            new = _N(data, bi, cur.parent); new.child[_bit(data, bi) ^ 1] = cur
            cur.parent.child[_bit(data, cur.parent.bit)] = new; cur.parent = new
        elif bi > cur.bit:
            new = _N(data, bi, cur)
            new.child[_bit(data, bi) ^ 1] = cur if _bit(cur.data, bi) == (_bit(data, bi) ^ 1) else root
            cur.child[_bit(data, cur.bit)] = new
        else:
            nb = _first1(data)
            if cur.child[_bit(data, bi)] is not root: nb = _mismatch(cur.child[_bit(data, bi)].data, data)
            new = _N(data, nb, cur); new.child[_bit(data, nb) ^ 1] = cur.child[_bit(data, bi)]
            cur.child[_bit(data, bi)] = new
        order.append(new)
    idx = {id(n): i for i, n in enumerate(order)}
    return [((n.bit & 0xffffffff), idx[id(n.child[0])], idx[id(n.child[1])]) for n in order]
