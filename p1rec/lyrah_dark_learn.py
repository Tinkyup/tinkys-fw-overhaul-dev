"""Owner 2026-12-02: Thanatos off Solel's learn set and onto Lyrah's; Lyrah's black magic trimmed to dark magic only
(spells whose item carries SID_闇魔法). Growth.bin, always from p1rec/bak_lyrdark/Growth.bin.
Lyrah loses: Bolganone, Ice Blade, Excalibur, Sagittae, Thoron, Bolting, Agnea's Arrow, Fimbulvetr Night.
Lyrah keeps: Banshee Θ, Luna Λ, Death Γ, Drowned Legion, Beckoning (her own spell). Thanatos row copied from Solel's
(Lv 0, white rank 11), placed after her Aura row."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Growth.bin'
K = IsFile(open('/home/claude/p1rec/bak_lyrdark/Growth.bin', 'rb').read())
RS = 72
def hdr(name):
    for lo, n in K.labels:
        if (K.pstr(n) if not isinstance(n, str) else n) == name: return lo
def rows(name):
    a = hdr(name); c = struct.unpack_from('<H', K.data, a + 0x12)[0]; b = K.target(a + 0x20)[1]; return a, c, b
def sid(o): return K.target(o + 40)[1]
def delete(at, n):
    end = at + n
    bad = [t for t, (k, v) in K.ptr.items() if not (at <= t < end) and k == 'd' and at <= v < end]
    assert not bad, bad
    del K.data[at:end]
    mv = lambda x: x - n if x >= end else x
    K.ptr = {mv(t): (k, mv(v) if k == 'd' else v) for t, (k, v) in K.ptr.items() if not (at <= t < end)}
    K.slot_order = [mv(t) for t in K.slot_order if not (at <= t < end)]
    for l in K.labels: assert not (at <= l[0] < end); l[0] = mv(l[0])
def renumber(name):
    a, c, b = rows(name)
    for i in range(c): struct.pack_into('<H', K.data, b + RS * i + 0x10, i)
def drop(name, sids):
    a, c, b = rows(name); gone = []
    for i in reversed(range(c)):
        o = b + RS * i
        if sid(o) in sids: gone.append((sid(o), struct.unpack_from('<H', K.data, o + 0x16)[0])); delete(o, RS)
    a, c2, b = rows(name); struct.pack_into('<H', K.data, a + 0x12, c2 - 0); 
    struct.pack_into('<H', K.data, a + 0x12, c - len(gone)); renumber(name)
    assert sorted(s for s, _ in gone) == sorted(sids), (name, gone)
    return gone
# Solel: Thanatos
a, c, b = rows('LID_ソレル'); th = [b + RS * i for i in range(c) if sid(b + RS * i) == 'SID_タナトス']; assert len(th) == 1
TH = bytes(K.data[th[0]:th[0] + RS]); th_slots = {t - th[0]: K.target(t) for t in K.ptr if th[0] <= t < th[0] + RS}
assert TH[0x20:0x23] == bytes([0, 6, 11]), TH[0x20:0x23].hex()
g1 = drop('LID_ソレル', ['SID_タナトス'])
# Lyrah: non-dark black spells
NON_DARK = ['SID_ボルガノン', 'SID_アイスブレード', 'SID_エクスカリバー', 'SID_アロー', 'SID_トロン', 'SID_サンダーストーム', 'SID_アグネアの矢', 'SID_フィンブルの夜']
g2 = drop('LID_ライラー', NON_DARK)
a, c, b = rows('LID_ライラー')
au = [i for i in range(c) if sid(b + RS * i) == 'SID_オーラ']; assert len(au) == 1
at = b + RS * (au[0] + 1); K.insert(at, RS); K.data[at:at + RS] = TH
for off, tg in th_slots.items():
    K.set_ptr(at + off, ('s', 'LID_ライラー') if tg == ('s', 'LID_ソレル') else tg)
struct.pack_into('<H', K.data, at + 0x16, g1[0][1])      # Solel's freed row id
a, c, b = rows('LID_ライラー'); struct.pack_into('<H', K.data, a + 0x12, c + 1); renumber('LID_ライラー')
open(G, 'wb').write(K.encode())
# check
K = IsFile(open(G, 'rb').read())
for n in ('LID_ソレル', 'LID_ライラー'):
    a, c, b = rows(n); print(n, c, [(K.data[b + RS * i + 0x20], K.data[b + RS * i + 0x21], K.data[b + RS * i + 0x22], sid(b + RS * i)) for i in range(c) if K.data[b + RS * i + 0x21] in (5, 6)])
ids = []
for lo, nm in K.labels:
    nm = K.pstr(nm) if not isinstance(nm, str) else nm
    if nm.startswith('LID_'):
        a, c, b = rows(nm); ids += [struct.unpack_from('<H', K.data, b + RS * i + 0x16)[0] for i in range(c)]
        assert all(struct.unpack_from('<H', K.data, b + RS * i + 0x10)[0] == i for i in range(c)), nm
        assert all(K.target(b + RS * i + 8)[1] == nm for i in range(c)), nm
print('row ids unique', len(ids) == len(set(ids)), len(ids))
