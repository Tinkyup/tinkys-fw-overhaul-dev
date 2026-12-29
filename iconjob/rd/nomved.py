"""Nomved's own ability icons and the icon of his link with his daughter Ninae (owner 2026-12-28: "do his personal abilities and learned unique and
class abilities have new icons?", "the new icons should be in the exact same style as base and added icons"). Drawn by crest_render.py, the renderer of
the mod's other ability icons, from the silhouettes of crest_art.py plus the new shapes below. usage: nomved.py <preview.png>"""
import sys; from pathlib import Path; sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
from crest_render import paths, render, sheet
ART = {   # outer shape | engraving | shadow, like crest_art.py
    'ripple': 'M20 18A20 9 0 1 0 20 36A20 9 0 1 0 20 18M20 20.4A15.4 6.4 0 1 1 20 33.2A15.4 6.4 0 1 1 20 20.4M20 24.2A9 2.6 0 1 0 20 29.4A9 2.6 0 1 0 20 24.2',
    'girl': 'M9 13Q11 2 23 2Q37 3 37 17Q37 29 42 44H15L17 35.5Q10.5 36.5 9.6 33Q10 31.4 9 30Q8.4 28.6 8.6 27L4.6 24.6Q8 21.5 9 18Z|M8.4 14.4Q18 14 22.6 8Q23 16 26 22Q29 30 27 44H25.4Q27 31 24.6 24.5Q22 19 21.4 12.6Q16 16.4 9 16ZM11 21.4L16.4 20.6 15.8 22.8 12 23.4ZM17 35.5Q21 33.5 22.4 29.6Q22 34 17.6 37.6Z|M26 6Q34 12 33 23Q33 34 38 44H29Q31 32 27 22Q24 14 26 6Z',
    'blesshand': 'M44 -6L33 -3Q23 0 13 6L3 12.5Q1.6 16 5.6 16L15 12.6 7 19Q7.4 22.4 11.4 21L20 16 15 22.4Q16.4 25.6 20 23.4L27 17.4 34 16.4 44 10Z||M31 12L44 3V10L33 17 26 18Z',
    'lotus2': 'M20 6Q28 16 25 30H15Q12 16 20 6ZM8 10Q16 15 14.6 30Q6 24 8 10ZM32 10Q34 24 25.4 30Q24 15 32 10ZM0 21Q8 22 13 30.5L27 30.5Q32 22 40 21Q37 37 20 37.5Q3 37 0 21Z|M12.6 14Q17 21 15.6 30.5H14.2Q15.4 21 12.6 14ZM27.4 14Q23 21 24.4 30.5H25.8Q24.6 21 27.4 14ZM13 30Q20 32.6 27 30L26 31.8Q20 34 14 31.8Z|M20 6Q28 16 25 30H20ZM32 10Q34 24 28 28ZM28 32Q33 24 40 21Q37 37 20 37.5Z',
    'eshield': 'M20 1Q29 6 37 5Q37 30 20 40Q3 30 3 5Q11 6 20 1ZM20 6Q12 10 8 10Q9 27 20 34Q31 27 32 10Q28 10 20 6Z||M20 34V40Q37 30 37 5L32 10Q31 27 20 34Z',
    'cross2': 'M15.5 2H24.5L23 15.5 38 14V23L23 21.5 25.5 38H14.5L17 21.5 2 23V14L17 15.5Z||M20 2H24.5L23 15.5 38 14V23L23 21.5 25.5 38H20Z',
}
paths.update({k: v.split('|') for k, v in ART.items()})
SPEC = {'IconRD_NomStill': 'b ~ring ripple,20,24,36 drop,20,13,25',            # Stillness: a drop over still water
        'IconRD_NomStillP': 'b ~star lotus2,20,26,33 drop,20,7,12',            # its prestige version: a lotus opening under the drop
        'IconRD_NomMercy': 'g ~sun handcup,19,25,36 heart,20,12,23',           # Rite of Mercy: an open hand holding out a heart
        'IconRD_NomWard': 'i ~sun eshield,20,20,38 +cross2,20,18.5,18',           # High Priest's Ward
        'IconRD_NomBless': 'm ~heart girl,19,26,27 blesshand,28,9,27'}        # Father's Blessing: his hand over his daughter's head
def pictures(): return {k: render(v) for k, v in SPEC.items()}
LINKS = {'SID_FW_静謐': 'IconRD_NomStill', 'SID_FW_P_静謐': 'IconRD_NomStillP', 'SID_FW_慈悲': 'IconRD_NomMercy', 'SID_FW_慈悲＋': 'IconRD_NomMercy',
         'SID_FW_ucls_ノムヴェデ': 'IconRD_NomWard', 'SID_[e]FW_ucls_ノムヴェデ': 'IconRD_NomWard', 'SID_FW_ucls_ノムヴェデ[h]': 'IconRD_NomWard',
         'SID_[e]FW_disp_Nomved_bond': 'IconRD_NomBless', 'SID_[e]FW_disp_Ninae_bond': 'IconRD_NomBless'}   # set by p1rec/nomved_ninae.py
def textures(archive):
    """add the pictures to Icon_System.arc.zst (or replace the ones of an earlier run); every other texture stays as it is"""
    import copy, struct, zstandard, bntx3
    from lind import read, lookup_ok, encode_rgba, resarc
    d, o, s, e, x, ts = read(archive); order = bntx3.str_order(x); assert bntx3.build(ts, x, order) == x
    old = [(t.name, bytes(t.data)) for t in ts]; mine = {(k + '^q').encode(): v for k, v in pictures().items()}
    like = next(t for t in ts if t.name == b'IconSkill_Enemy^q'); bh = 1 << struct.unpack_from('<I', like.brti, 0x34)[0]
    for name, im in mine.items():
        data = encode_rgba(im, bh); data += bytes(like.size - len(data))
        t = next((t for t in ts if t.name == name), None)
        if t is None: t = copy.copy(like); t.brti = bytearray(like.brti); t.name = name; ts.append(t); order.append(name)
        t.data = data
    if [(t.name, bytes(t.data)) for t in ts] == old: return False
    packed = bntx3.build(ts, x, order); assert lookup_ok(packed)
    archive.write_bytes(zstandard.ZstdCompressor(level=19, write_checksum=True).compress(resarc(d, o, s, e, packed)))
    now = {t.name: bytes(t.data) for t in read(archive)[-1]}
    assert set(now) == {n for n, _ in old} | set(mine) and all(now[n] == b for n, b in old if n not in mine)
    return True
if __name__ == '__main__': sheet(list(pictures().values()), 8, sys.argv[1], 5)
