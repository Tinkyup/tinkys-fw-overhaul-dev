"""Maria (Mahna), Long, Castor, Fortuna: (1) hub lines replaced by their own voiced story lines word for word, voice
reference pointing at that line; (2) every other mod-written hub line of theirs that had no voice reference gets a
short clip of theirs by mood. Only lines written for the mod are touched; the game's own lines are left alone."""
import sys, struct, re, glob, os, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
S = lambda c, k: ('Scout', f'MID_LGV_Scout_{c}_{k}')
Gf = lambda c, k: ('GiftReaction', f'MID_GiftReaction_Gratitude_{k}_{c}_m01_001')
Me = lambda c, k: ('Meal', f'MID_SV_Meal_{c}_{k}')
Li = lambda c, k: ('LikesDislikes', f'MID_Likes_{c}_{k}')
O = {
 # Maria (Mahna)
 S('Mna', 'm01_001'): ('MID_EV14_109_m01_029', '——什么人！？\n谁在那里？'),
 S('Mna', 'm01_002'): ('MID_EV14_014_m01_034', '话说，\n你们接下来要去哪里呢？'),
 S('Mna', 'm01_003'): ('MID_EV14_057_m01_010', '作为答谢，\n我可以告诉你一两个秘密。'),
 S('Mna', 'm02_001'): ('MID_EV14_056_m01_028', '那么……\n我们就开始吧。'),
 S('Mna', 'm03_001'): ('MID_EV12_056_m01_016', '……时间差不多了，\n我得走了。'),
 S('Mna', 'm04_001'): ('MID_EV14_055_m01_010', '这不关你的事吧。'),
 S('Mna', 'm04_002'): ('MID_SC14_14_m07_003', '嗯？我可没理由\n要告诉你这些。'),
 Gf('Mna', 'MORE'): ('MID_EV12_059_m01_010', '啊……\n我的心跳得好快。'),
 Gf('Mna', 'LESS'): ('MID_EV12_039_m01_001', '这到底是怎么回事？'),
 Me('Mna', 'm01_01'): ('MID_EV14_003_m01_042', '甜如蜜？还是说，\n像特芙一样微苦呢？'),
 Me('Mna', 'm03_01'): ('MID_EV12_102_m01_006', '啧……\n看来这次我选错了对手。'),
 Li('Mna', 'm01'): ('MID_EV14_055_m01_014', '……够了。'),
 # Long
 S('Lon', 'm02_001'): ('MID_LGV_1SEO_c09_Lon_m01_005', '所以……\n老夫也当你们是自己的家人。'),
 S('Lon', 'm04_001'): ('MID_MV13_09_m014', '想必是哪里弄错了。'),
 Li('Lon', 'm01'): ('MID_EV13_102_m01_002', '一言以蔽之，难以下咽。'),
 # Castor
 Gf('Cas', 'MORE'): ('MID_EV11_060_m01_013', '不过——\n我还挺喜欢它的。'),
 Gf('Cas', 'NORMAL'): ('MID_EV11_060_m01_008', '这……\n跟以前收到的那个一样啊。'),
 Gf('Cas', 'LESS'): ('MID_EV11_005_m01_016', '这个嘛……\n我可有点招架不住。'),
 Gf('Cas', 'BIRTHDAY'): ('MID_EV11_100_m01_033', '不过呢，我这辈子过得不错，\n没有一点后悔。'),
 Me('Cas', 'm03_01'): ('MID_EV11_003_m01_028', '呃……*咳* *咳*'),
 Li('Cas', 'm01'): ('MID_EV11_006_m01_016', '哼。*叹气*'),
 # Fortuna
 Gf('Fot', 'MORE'): ('MID_EV30_003_m01_001', '嗯！这是个好兆头。'),
 Gf('Fot', 'NORMAL'): ('MID_EV30_123_m01_022', '不。吾仔细想了一下，\n这倒也合适。'),
 Gf('Fot', 'LESS'): ('MID_EV30_015_m01_033', '……不，\n不值一提。'),
 Gf('Fot', 'BIRTHDAY'): ('MID_EV10_100_m01_001', '命运之轮\n已经开始转动了。'),
 Me('Fot', 'm03_01'): ('MID_EV30_027_m01_001', '呃……'),
}
CLIP = {'Mna': dict(neutral=['MID_EV14_056_m01_028', 'MID_EV12_031_m01_004'], happy=['MID_EV14_014_m01_013', 'MID_EV12_059_m01_010'], sour=['MID_EV14_055_m01_001', 'MID_EV14_055_m01_014']),
        'Lon': dict(neutral=['MID_LevelUp_Lon0_00', 'MID_Skill_LevelUp_Lon0_00', 'MID_LevelUp_Lon0_02'], happy=['MID_LevelUp_Lon0_01', 'MID_Skill_LevelUp_Lon0_02'], sour=['MID_EV13_102_m01_002']),
        'Cas': dict(neutral=['MID_EV11_004_m01_014', 'MID_EV11_002_m01_002', 'MID_EV11_102_m01_017'], happy=['MID_Skill_LevelUp_Cas0_01'], sour=['MID_EV11_006_m01_016']),
        'Fot': dict(neutral=['MID_EV30_000_m01_025', 'MID_EV20_008_m01_024', 'MID_EV30_123_m01_021'], happy=['MID_EV30_003_m01_001'], sour=['MID_EV30_027_m01_001', 'MID_EV30_110_m01_029'])}
def mood(lab):
    if re.search(r'Gratitude_(MORE|BIRTHDAY)|Meal_\w+_m01|Likes_\w+_m0[34]|Scout_\w+_m02', lab): return 'happy'
    if re.search(r'Gratitude_LESS|Meal_\w+_m03|Likes_\w+_m01|Scout_\w+_m0[34]', lab): return 'sour'
    return 'neutral'
VAN = set(); src = {}; need = {v[0] for v in O.values()} | {x for c in CLIP.values() for m in c.values() for x in m}
for f in glob.glob(V + 'USen/*.zst'):
    try: M, _ = msbtx.load(f)
    except Exception: continue
    VAN |= set(M.labels)
    for l in need & set(M.labels): src[l] = re.sub(rb'\x0e.{6}', b'', M.texts[M.labels[l]].split(b'\0')[0], flags=re.S).decode()
miss = [l for l in need if l not in src and not re.search('LevelUp_(Lon|Cas)', l)]; assert not miss, miss
def fget(M, i, n):
    o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; t = bytes(M.atr_tail); return t[o:t.find(b'\0', o)].decode('utf8', 'replace')
rep = clip = 0
for lang in ('USen', 'CNzh'):
    for p in sorted(glob.glob(G + lang + '/*.msbt.zst')):
        b = os.path.basename(p)[:-9]
        if not re.match(r'(Scout|GiftReaction|Meal|LikesDislikes|LG_\d_M\d\d)$', b): continue
        M, _ = msbtx.load(p)
        if not M.atr or len(M.atr_pos) < 16: continue
        def fset(i, n, val):
            off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
        ch = 0; cnt = {}
        for lab in sorted(M.labels):
            m = re.search(r'_(Mna|Lon|Cas|Fot)_', lab)
            if not m or lab in VAN or lab.startswith('MID_LGA'): continue
            i = M.labels[lab]; t = M.texts[i].split(b'\0')[0]
            if not t or t.startswith(b'<'): continue
            o = O.get((b, lab))
            if o:
                txt = src[o[0]] if lang == 'USen' else o[1]
                M.texts[i] = (txt + '\x00').encode(); fset(i, 14, o[0]); fset(i, 15, o[0]); rep += 1; ch += 1
            elif not fget(M, i, 14):
                c = m.group(1); opts = CLIP[c][mood(lab)]; k = cnt.get((c, mood(lab)), 0); cnt[(c, mood(lab))] = k + 1
                fset(i, 14, opts[k % len(opts)]); fset(i, 15, opts[k % len(opts)]); clip += 1; ch += 1
        if ch: open(p, 'wb').write(C.compress(M.encode()))
found = {k for k in O}
print('word-for-word lines', rep // 2, 'of', len(O), '| other lines given a clip', clip // 2)
