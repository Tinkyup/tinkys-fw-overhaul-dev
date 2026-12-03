"""Eishet / Yanjin hub lines borrow their short voiced story lines (attribute fields 14 / 15, the way Castor's and
Long's added lines borrow a clip): scout talk, gift reactions, meal lines, likes, monthly lines."""
import sys, struct, re, glob, os, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'
C = zstandard.ZstdCompressor(level=19)
VOX = {'Ish': dict(neutral=['MID_EV11_068_m01_007', 'MID_EV11_068_m01_003'],            # "I see." / "Is that so?"
                   happy=['MID_MV11_07_m004', 'MID_EV14_055_m01_011'],                   # giggle / "Eeheehee! It's too good!"
                   sour=['MID_EV14_055_m01_029']),                                       # "Hmph!"
       'Gan': dict(neutral=['MID_EV12_013_m01_014', 'MID_EV12_105_m01_001'],            # "Hm." / "Hm?"
                   happy=['MID_EV12_013_m01_014'], sour=['MID_EV14_068_m01_017'])}       # "Hrm..."
def mood(lab):
    if re.search(r'Gratitude_(MORE|BIRTHDAY)|Meal_\w+_m01|Likes_\w+_m0[34]|Scout_\w+_m02', lab): return 'happy'
    if re.search(r'Gratitude_LESS|Meal_\w+_m03|Likes_\w+_m01|Scout_\w+_m0[34]', lab): return 'sour'
    return 'neutral'
tot = 0
for lang in ('USen', 'CNzh'):
    for p in sorted(glob.glob(G + lang + '/*.msbt.zst')):
        b = os.path.basename(p)
        if not (b.startswith(('Scout.', 'GiftReaction.', 'Meal.', 'LikesDislikes.')) or re.match(r'LG_\d_M\d\d\.', b)): continue
        M, _ = msbtx.load(p)
        if not M.atr or len(M.atr_pos) < 16: continue
        def fset(i, n, val):
            off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
        n = 0; cnt = {'Ish': 0, 'Gan': 0}
        for lab in sorted(M.labels):
            m = re.search(r'_(Ish|Gan)_', lab)
            if not m or lab.startswith('MID_LGA'): continue
            i = M.labels[lab]; t = M.texts[i].split(b'\0')[0]
            if not t or t.startswith(b'<'): continue
            opts = VOX[m.group(1)][mood(lab)]; v = opts[cnt[m.group(1)] % len(opts)]; cnt[m.group(1)] += 1
            fset(i, 14, v); fset(i, 15, v); n += 1
        if n: open(p, 'wb').write(C.compress(M.encode())); tot += n
print('lines given a voice clip', tot)
