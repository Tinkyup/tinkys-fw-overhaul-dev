"""Replay actual DWT, Attack menu and DPI instructions across simulated Fortuna restores."""
from pathlib import Path
import json
import struct
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as reg


def main():
    root = Path(__file__).resolve().parents[1]
    cpu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    cpu.mem_map(0x100000, 0x2400000)
    cpu.mem_map(0x3000000, 0x400000)
    mem = (root/'exefs/main.mem').read_bytes()
    for start, end in [(0x7ac700, 0x7ac8a8), (0x65cd00, 0x65cde0)]:
        cpu.mem_write(start, mem[start:end])
    for a in [0x7ac704, 0x7ac8a0]:  # pointer authentication in the native hash
        cpu.mem_write(a, bytes.fromhex('1f2003d5'))
    raw = next((root/'out143').glob('*/Mods/exefs/DB93*.ips')).read_bytes()
    p = 5
    while raw[p:p+4] != b'EEOF':
        a, n = struct.unpack_from('>IH', raw, p)
        assert n
        cpu.mem_write(a-256, raw[p+6:p+6+n])
        p += 6+n
    entries = json.loads((root/'p1rec/bak_duel/dpi.json').read_text())

    def put(a, v, n=8):
        cpu.mem_write(a, v.to_bytes(n, 'little'))

    def x(i, value=None):
        r = getattr(reg, 'UC_ARM64_REG_X'+str(i))
        if value is not None:
            cpu.reg_write(r, value)
        return cpu.reg_read(r)

    def native(c, a, size, data):
        if a == 0x849560:
            put(x(0), 2, 4)
        else:
            x(0, bytes(c.mem_read(x(0), 80)).index(0))
        c.reg_write(reg.UC_ARM64_REG_PC, x(30))

    for a in (0x849560, 0x1a41fd0):
        cpu.hook_add(UC_HOOK_CODE, native, begin=a, end=a)

    def run(a, end=0x2400000):
        x(30, 0x2400000)
        cpu.reg_write(reg.UC_ARM64_REG_SP, 0x33ff000)
        cpu.emu_start(a, end, count=8000)
        assert cpu.reg_read(reg.UC_ARM64_REG_PC) == end
        assert cpu.reg_read(reg.UC_ARM64_REG_SP) == 0x33ff000

    row, items, table = 0x3300000, 0x3130000, 0x3000080
    put(0x220ab10, 0x3000000)
    put(0x3000030, table)
    put(table+8, 0x3280000)
    put(table+16, 1)
    put(table+32, 5)
    put(0x3280000, 0x3280100)
    put(0x3280100, 0x3280200)
    for i in (1, 2, 3):
        obj = items+i*0x400
        put(items+i*8, obj)
        put(obj+0x48, 0x100 if i == 1 else 0x105, 2)
        put(obj+0x57, 20, 1)
    units = [0x3001000+j*0x2000 for j in range(5)]
    for j, unit in enumerate(units):
        name = f'PID_テスト{j}'.encode()
        person = unit+0x1000
        put(unit+0x188, person)
        put(person+8, person+0x80)
        cpu.mem_write(person+0x80, name+b'\0')
        key = 0xcbf29ce484222325
        for b in name+b'_D':
            key = (key*0x100000001b3 & ((1<<64)-1)) ^ b
        node = 0x3280200+j*64
        put(node, node+64 if j<4 else 0)
        put(node+8, key)
        put(node+16, key)
        put(node+24, person+0x200)
        for k in range(3):
            put(unit+0x33c+k*8, k+1, 2)
        put(unit+0x570, unit+0x1800)
        put(unit+0x578, unit+0x1804)
        put(unit+0x1800, 2, 4)
        if j<4:
            put(0x22b3d2c, (j%2+1) | ((j%2)<<16), 4)
            x(0, unit)
            x(1, 1-j%2)
            run(entries['DWT'])
            assert x(0) == 1

    def check(slot, enabled, expected):
        put(row+0x28, slot, 4)
        put(row+0x52, 7, 1)
        x(0, row)
        x(8, enabled)
        run(0x1652048, 0x165204c)
        assert cpu.mem_read(row+0x52, 1)[0] == expected

    for j, unit in enumerate(units):
        put(row+0x58, unit)
        for state in (0, 99999, 2, (1<<17)|2):
            put(unit+0x1220, state, 4)
            first = 0 if state>>17 else j%2 if j<4 else None
            for slot in range(3):
                check(slot, 1, slot == first)
                check(slot, 0, 0)
            x(21, unit)
            x(9, items)
            run(entries['DPI'])
            assert x(10) == (1-first if first is not None else 30)
        put(unit+0x578, unit+0x1800)
        check(2, 1, 1)
    print('Four simultaneous pairs, missing history, native priority and expiration passed')


if __name__ == '__main__':
    main()
