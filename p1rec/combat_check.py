"""Verify installed combat records and the cross-script spell call before packaging."""
from pathlib import Path
import json
import struct
import sys

HERE = Path(__file__).resolve().parent
HOOKS = {
    'duel': (0x794a84, 0x76bed0, 0x79770c, 0x1868330),
    'dwspell': (0x7ec5ac,),
    'shieldscene': (0x1086ae8, 0x1089540, 0x11299a8),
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
        if a < end or a <= 0x10b51dc < a+len(v):
            raise ValueError(f'Overlap or retired camera hook at {a:#x}')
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
    print('combat hooks and selected-tome lookup: ok')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
