"""Nintendo _DIC radix tree (as used in BNTX/BFRES)."""
def _bit(name: bytes, n: int) -> int:
    i = n >> 3
    if i >= len(name): return 0
    return (name[len(name) - 1 - i] >> (n & 7)) & 1
def _first_diff(a: bytes, b: bytes) -> int:
    for n in range(max(len(a), len(b)) * 8):
        if _bit(a, n) != _bit(b, n): return n
    raise ValueError('duplicate key')
def build(keys):
    """keys: list[bytes] in file order. returns list of (ref, left, right, key) with entry 0 = root."""
    nodes = [[-1, 0, 0, b'']]       # ref, left, right, key
    for key in keys:
        # search best match
        cur = 0; nxt = nodes[0][1]
        while nodes[cur][0] < nodes[nxt][0]:
            cur = nxt
            nxt = nodes[nxt][2] if _bit(key, nodes[nxt][0]) else nodes[nxt][1]
        b = _first_diff(key, nodes[nxt][3])
        cur = 0; nxt = nodes[0][1]
        while nodes[cur][0] < nodes[nxt][0] and nodes[nxt][0] < b:
            cur = nxt
            nxt = nodes[nxt][2] if _bit(key, nodes[nxt][0]) else nodes[nxt][1]
        idx = len(nodes)
        if _bit(key, b): node = [b, nxt, idx, key]
        else: node = [b, idx, nxt, key]
        nodes.append(node)
        if cur == 0 or not _bit(key, nodes[cur][0]):
            if cur == 0: nodes[0][1] = idx
            else: nodes[cur][1] = idx
        else:
            nodes[cur][2] = idx
    return nodes
