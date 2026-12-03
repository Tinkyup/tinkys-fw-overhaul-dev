"""Maria-only text for the standalone pack: base-game msbt + Maria's entries copied from the main mod."""
import sys, os, re, json, struct, zstandard
sys.path.insert(0, '/home/claude')
import msbtx

MOD = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'
VAN = '/home/claude/msg_in/usen/'
OUT = '/home/claude/maria_pack/04007EF01F8AE000/Playable Maria/romfs/Msg/'
MSIDS = set(json.load(open('/home/claude/maria_pack/skill_msids.json')))
MNA = re.compile(r'_Mna(?:[_01]|$)')
FILES = (['Skill', 'Levelup', 'LikesDislikes', 'Meal', 'Scout', 'ScoutInfo', 'System_Facility', 'GiftReaction'] +
         [f'LG_1_M{m:02d}' for m in range(2, 13)] + [f'LG_2_M{m:02d}' for m in range(1, 5)] +
         [f'LG_3_M{m:02d}' for m in range(2, 7)])

def getf(M, i, n):
    off = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob
    e = M.atr_tail.find(b'\x00', off); return bytes(M.atr_tail[off:e])
def add_str(M, b):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + b + b'\x00'; return off

def wanted(fn, label):
    if fn == 'Skill': return label in MSIDS
    return bool(MNA.search(label))

C = zstandard.ZstdCompressor(level=19)
report = []
for lang in ('USen', 'CNzh'):
    os.makedirs(OUT + lang, exist_ok=True)
    for fn in FILES:
        name = fn + '.msbt.zst'
        M, _ = msbtx.load(MOD + lang + '/' + name); V, _ = msbtx.load(VAN + lang + '/' + name)
        labs = [l for l in M.bucket_order if wanted(fn, l) and l not in V.labels]
        changed = [l for l in M.labels if wanted(fn, l) and l in V.labels and M.texts[M.labels[l]] != V.texts[V.labels[l]]]
        if V.atr: assert V.atr_es == M.atr_es and V.atr_pos == M.atr_pos, (lang, fn)
        like = next(iter(V.labels))
        for l in labs:
            mi = M.labels[l]
            V.add(l, M.texts[mi], like); vi = V.labels[l]
            if V.atr:
                rec = bytearray(M.atr_recs[mi]); V.atr_recs[vi] = rec
                for n in range(len(V.atr_pos)):
                    struct.pack_into('<I', rec, V.atr_pos[n], add_str(V, getf(M, mi, n)))
            if V.tsy is not None and M.tsy is not None: V.tsy[vi] = M.tsy[mi]
            if V.aocm is not None and M.aocm is not None: V.aocm[vi] = M.aocm[mi]
        assert not changed, (lang, fn, changed)
        open(OUT + lang + '/' + name, 'wb').write(C.compress(V.encode()))
        # read back
        B, _ = msbtx.load(OUT + lang + '/' + name)
        assert all(B.texts[B.labels[l]] == M.texts[M.labels[l]] for l in labs)
        assert all(B.texts[B.labels[l]] == V.texts[V.labels[l]] for l in V.labels if l not in labs)
        if B.atr:
            for l in labs:
                assert [getf(B, B.labels[l], n) for n in range(len(B.atr_pos))] == [getf(M, M.labels[l], n) for n in range(len(M.atr_pos))]
        report.append(f'{lang} {name}: +{len(labs)}')
print('\n'.join(report))
open('/home/claude/maria_pack/msg_log.txt', 'w').write('\n'.join(report))
