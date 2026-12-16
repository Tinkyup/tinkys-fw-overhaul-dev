"""Double Repair playback after repair_forge_signals.py, one key per frame."""
from pathlib import Path
import re
import shutil
import struct
import zstandard
from bfres import ext_files, fskas, load, u32

ROOT = Path(__file__).resolve().parents[1]
AB = ROOT / 'out143/04007EF01F8AE000/Mods/romfs/Animation/AB'
BACKUP = ROOT / 'p1rec/bak_repairspeed'
BACKUP.mkdir(exist_ok=True)


def retime(path):
    original = BACKUP / path.name
    if not original.exists():
        shutil.copyfile(path, original)
    source = load(original)
    data = bytearray(source)
    anim, = fskas(source)
    curves = [c for bone in anim.bones for c in bone.curves]
    assert u32(source, anim.o + 0x40) == 400 and u32(source, anim.o + 0x44) == len(curves) > 0
    assert u32(source, anim.o + 0x48) == len(curves) * 4 * 408
    struct.pack_into('<I', data, anim.o + 0x40, 200)
    struct.pack_into('<I', data, anim.o + 0x48, len(curves) * 4 * 208)
    # The forge generator uses float frame indices and normalized cubic coefficients.
    for c in curves:
        assert (c.flags, c.start, c.end, c.nkeys) == (0, 0, 400, 401)
        assert struct.unpack_from('<401f', source, c.frames_off) == tuple(range(401))
        struct.pack_into('<401f', data, c.frames_off, *(i / 2 for i in range(401)))
        struct.pack_into('<f', data, c.o + 0x1c, 200)
    slot, off, size = [(s, o, n) for s, o, n in ext_files(source) if b'm_duration' in source[o:o+n]][0]
    text = source[off:off+size]
    # Duplicate Signal_Sound etc. keys are intentional. Never round-trip through a dict.
    assert text.count(b'"m_duration":400') == 1
    text = text.replace(b'"m_duration":400', b'"m_duration":200')
    text = re.sub(rb'"Frame":([0-9.]+)', lambda m: b'"Frame":%g' % (float(m[1]) / 2), text)
    hits = re.findall(rb'"Frame":([0-9.]+),"Label":"SE_EVT_Weapon_Forge_Add"', text)
    assert len(hits) == 3 and hits == re.findall(rb'"Frame":([0-9.]+),"Particle":', text)
    assert all(0 <= float(v) <= 200 for v in re.findall(rb'"Frame":([0-9.]+)', text))
    assert data[off:off+size] == source[off:off+size] and not data[off+size]
    room = size
    while off + room < len(data) and not data[off+room]:
        room += 1
    assert len(text) < room
    data[off:off+room] = text.ljust(room, b'\0')
    struct.pack_into('<I', data, slot+8, len(text))
    for c in curves:
        keys = slice(c.keys_off, c.keys_off + 16*c.nkeys)
        assert data[keys] == source[keys]
    assert len(data) == len(source) and u32(data, fskas(data)[0].o + 0x40) == 200
    previous = bytes(data)
    for c in curves:
        # Retain the original allocations and relocation slots. Recompute normalized
        # linear segments between successive even poses, including the end pose.
        values = [struct.unpack_from('<f', source, c.keys_off+32*i)[0] for i in range(201)]
        struct.pack_into('<H', data, c.o+0x12, 201)
        struct.pack_into('<201f', data, c.frames_off, *range(201))
        for i,v in enumerate(values):
            struct.pack_into('<4f',data,c.keys_off+16*i,v,values[min(i+1,200)]-v,0,0)
    updated = [c for b in fskas(data)[0].bones for c in b.curves]
    assert len(updated) == len(curves)
    for c in updated:
        assert (c.nkeys,c.start,c.end) == (201,0,200)
        assert struct.unpack_from('<201f',data,c.frames_off) == tuple(range(201))
        assert all(data[c.keys_off+i*16:c.keys_off+i*16+4] ==
                   source[c.keys_off+i*32:c.keys_off+i*32+4] for i in range(201))
    sampled = bytes(data)
    # The combat command uses Dance, not the map Command gesture. Cue the
    # effect while hammering. Match the corresponding vanilla 380 Dance
    # signal payloads without changing range, B_Cancel, sounds or sparks.
    pos = ('-0.3906495,1.081826,-0.3258146,0' if '342MA' in path.name
           else '-0.3592871,0.9820282,-0.2330246,0')
    def cue(t, frame, kind, extra=b''):
        anchor = b'"Signal_Particle":{"Frame":'+frame+b','
        assert t.count(anchor) == 1
        return t.replace(anchor,b'"Signal_'+kind+b'":{"Frame":'+frame+extra+b'},'+anchor)
    text = cue(text,hits[0],b'Chant',b',"ShootDir":[0,0,1,0]')
    text = cue(text,hits[1],b'Shoot',b',"ShootPos":['+pos.encode()+b']')
    assert len(text) < room
    frames = list(map(float,re.findall(rb'"Frame":([0-9.]+)',text)))
    assert frames == sorted(frames) and frames[-1] <= 200 and b'"Signal_B_Cancel":{"Frame":182}' in text
    assert text.count(b'"Signal_Shoot"') == text.count(b'"Signal_Chant"') == 1
    data[off:off+room] = text.ljust(room,b'\0')
    struct.pack_into('<I',data,slot+8,len(text))
    current = load(path)
    assert current in (source, previous, sampled, data), 'Unexpected clip changes since backup'
    timing_backup = ROOT / 'p1rec/bak_repaircues' / path.name
    timing_backup.parent.mkdir(exist_ok=True)
    if not timing_backup.exists():
        shutil.copyfile(path,timing_backup)
    backup = ROOT / 'p1rec/bak_repairkeys' / path.name
    backup.parent.mkdir(exist_ok=True)
    if not backup.exists():
        shutil.copyfile(path,backup)
    if current != data:
        path.write_bytes(zstandard.ZstdCompressor(level=19).compress(data))
    assert load(path) == data
    print(path.name, len(curves), 'curves, hits', hits, 'changed bytes', sum(x != y for x,y in zip(source,data)), 'rewritten', current != data)


if __name__ == '__main__':
    for sex in 'MF':
        retime(AB / f'342{sex}A/W3/AB_342{sex}A_W3_Dance.bfres.zst')
