"""Verify installed combat records and the cross-script spell call before packaging."""
from pathlib import Path
import json
import struct
import sys

HERE = Path(__file__).resolve().parent
HOOKS = {
    'duel': (0x778950, 0x7974c8, 0x1652048, 0x794a84, 0x76bed0, 0x79770c, 0x1868330, 0x6c9898, 0x1086afc, 0x107e080, 0x107ecc0, 0x7641a0, 0x15f4ff0, 0x15f4ce0, 0x15f3ef4, 0x15f8254, 0x15f8714,
             0x15f3c68, 0x15f3cc8, 0x15f3d38, 0x15f3da4, 0x15f3e10, 0x15f3e7c),
    'dwspell': (0x7ec5ac,),
    'shieldscene': (0x1086ae8, 0x1086b50, 0x1089540, 0x11299a8, 0x1128e34, 0x1129124),
    'repairhammer': (0x7baf38, 0x820c6c),
}


def check(root):
    path, = (root/'Mods/exefs').glob('*.ips')
    raw = path.read_bytes()
    if raw[:5] != b'IPS32' or raw[-4:] != b'EEOF':
        raise ValueError('Invalid combat IPS')
    records = {}
    p = 5
    while p < len(raw)-4:
        a,n = struct.unpack_from('>IH',raw,p)
        p += 6
        if n == 0 or a-256 in records or p+n > len(raw)-4:
            raise ValueError(f'Unexpected combat IPS record at {a:#x}')
        records[a-256] = raw[p:p+n]
        p += n
    end = 0
    for a,v in sorted(records.items()):
        if a < end or any(a < site+4 and site < a+len(v) for site in (0x10b51dc, 0x820500, 0x136506c)):
            raise ValueError(f'Overlap or unexpected camera/shared fade patch at {a:#x}')
        end = a+len(v)

    def destination(a):
        word, = struct.unpack('<I',records[a])
        if word & 0x7c000000 != 0x14000000:
            return None
        return a + (((word & 0x3ffffff) ^ 0x2000000) - 0x2000000)*4

    owned = {}
    seen = set()
    for name, hooks in HOOKS.items():
        entries = json.loads((HERE/f'bak_{name}/written.json').read_text())
        active = owned[name] = {i-256 for i in entries}
        if active & seen or not active <= records.keys():
            raise ValueError(f'{name}: missing or conflicting records')
        seen.update(active)
        for a in hooks:
            if a not in active or destination(a) not in active:
                raise ValueError(f'{name}: incorrect branch at {a:#x}')
    dpi = json.loads((HERE/'bak_duel/dpi.json').read_text())['DPI']
    if dpi not in owned['duel'] or not any(destination(a)==dpi for a in owned['dwspell']):
        raise ValueError('Re-run dw_spell_code.py after duel_code.py')
    # DWL passes a hash and a nullable string pointer. A hash alone leaves
    # the skill ID in the pointer field on the native lookup's miss path.
    spell = {int.from_bytes(records[a], 'little') for a in owned['dwspell']}
    if not {0xa9047fe8, 0xa903ffec} <= spell:  # stp x8/x12, xzr, [sp,#64/56]
        raise ValueError('Incomplete Dual Wield lookup keys')
    # Each attack_magic expansion subtracts 0x105 from the kind/purpose pair.
    # Both strike types, weapon pairing restriction, and the look filter.
    if 0x15f3bd8 in records:
        raise ValueError('Dual Wield must retain both inventory lists')
    for owner, expected in [('duel', 3), ('dwspell', 2)]:
        words = (int.from_bytes(records[a], 'little') for a in owned[owner])
        if sum(w & 0xfffffc00 == 0x51041400 for w in words) != expected:
            raise ValueError(f'{owner}: check Dual Wield attack magic filters')
    print('combat hooks and follow-up item lookup: ok')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
