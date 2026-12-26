"""Dungeon party without a fixed lord: build the IPS32 for main 1.2.0.

usage: python3 -B native12/dungeon_party.py CODE OUT_DIR
CODE    = decoded first segment of main (loads at 0), e.g. deliver195/patch12/seg10
OUT_DIR = patch folder; the IPS goes to OUT_DIR/exefs/<build, padded with 0 to 64>.ips

Two menus hand the unit screen a list {party size, units that must stay}: the one at a dungeon's
entrance (131072 0x106cc90) and the one in the menu inside a dungeon (131072 0xe37d30). The game puts
your lord (user data +0x60) in it. The list's end is taken from the write `str x21,[x0],#8`; without the
step of 8 the list is empty, which every reader of it accepts. The screens still refuse an empty party.
"""
import struct
import sys
from pathlib import Path

BUILD = 'BDE67CF40E0FE77113188F3AA9D01DD545C6B536'
OLD, NEW = 0xf8008415, 0xf9000015            # str x21,[x0],#8 -> str x21,[x0]
# address: words around it, None where the build may differ
SITES = {
    0x107528c: {-4: 0xf90007e0, 4: 0x910003e1, 8: 0xa90103e0},       # str x0,[sp,#8]; mov x1,sp; stp x0,x0,[sp,#0x10]
    0xe3ec94: {-4: 0xf90013e0, 4: 0x910063e1, 8: 0xa90283e0},        # str x0,[sp,#0x20]; add x1,sp,#0x18; stp x0,x0,[sp,#0x28]
}

def build(code):
    out = b'IPS32'
    for at, near in sorted(SITES.items()):
        word = lambda a: struct.unpack_from('<I', code, a)[0]
        assert word(at) == OLD, (hex(at), hex(word(at)))
        for step, want in near.items():
            assert word(at + step) == want, (hex(at + step), hex(word(at + step)))
        out += struct.pack('>IH', at + 0x100, 4) + struct.pack('<I', NEW)
    return out + b'EEOF'

if __name__ == '__main__':
    data = build(Path(sys.argv[1]).read_bytes())
    path = Path(sys.argv[2]) / 'exefs' / (BUILD.ljust(64, '0') + '.ips')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(path, len(data), 'bytes,', len(SITES), 'records')
