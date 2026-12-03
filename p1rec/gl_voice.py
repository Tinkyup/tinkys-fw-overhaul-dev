"""Gilchris / Lechner: every mod-written spoken line of theirs gets a voice that can play - a reference (attribute
offsets 61 / 65) to one of their own voiced story lines, by mood; lines that are a story line word for word point
at that line. Neither has reaction clips (V_PTV), so references are the only source."""
import sys, struct, glob, os, re, collections, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
VOX = {'ギルキルス': dict(n=['MID_EV20_017_m01_025', 'MID_EV20_017_m01_019'], h=['MID_EV20_017_m01_019', 'MID_EV20_017_m01_025'], s=['MID_EV14_109_m01_004', 'MID_EV14_061_m01_023']),
       'レヒネル': dict(n=['MID_EV14_023_m01_022', 'MID_EV14_036_m01_015'], h=['MID_EV14_036_m01_045', 'MID_EV14_036_m01_042'], s=['MID_EV14_037_m01_006', 'MID_EV14_023_m01_033'])}
EXACT = {'MID_LevelUp_Max_Gil0_00': 'MID_EV20_017_m01_025', 'MID_LevelUp_Min_Gil0_00': 'MID_EV14_109_m01_004', 'MID_SV_StageAct_Gil_m04_01': 'MID_EV14_109_m01_004',
         'MID_SV_ArenaTrain_Gil_m06_01': 'MID_EV_DIE_SC30_03_Gil_001'}
def mood(lab):
    if re.search(r'Gratitude_(MORE|BIRTHDAY)|Meal_\w+_m01|Likes_\w+_m0[34]|Scout_\w+_m02|LevelUp_Max|ClassChange', lab): return 'h'
    if re.search(r'Gratitude_LESS|Meal_\w+_m03|Likes_\w+_m01|Scout_\w+_m0[34]|LevelUp_Min', lab): return 's'
    return 'n'
van = set()
for p in glob.glob(V + 'USen/*.msbt.zst'):
    try: van |= set(msbtx.load(p)[0].labels)
    except Exception: pass
for d in VOX.values():
    for l in sum(d.values(), []): assert l in van, l
for l in EXACT.values(): assert l in van, l
plan = {}; rep = collections.Counter()
for lang in ('USen', 'CNzh'):
    for p in sorted(glob.glob(G + lang + '/*.msbt.zst')):
        b = os.path.basename(p)[:-9]; M, _ = msbtx.load(p)
        if not M.atr or len(M.atr_recs[0]) < 74: continue
        def sget(r, pos):
            t = bytes(M.atr_tail); o = struct.unpack_from('<I', r, pos)[0] - M._ob; return t[o:t.find(b'\0', o)].decode('utf8', 'replace') if 0 <= o < len(t) else ''
        def sset(r, pos, val):
            off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', r, pos, off)
        ch = 0; cnt = collections.Counter()
        for l in sorted(M.labels):
            if l in van: continue
            i = M.labels[l]; r = M.atr_recs[i]; pid = sget(r, 12); t = M.texts[i].split(b'\0')[0]
            if pid not in VOX or not t or t.startswith(b'<TH>') or l.startswith('MID_LGA'): continue
            if lang == 'USen':
                if l in EXACT: plan[l] = EXACT[l]
                elif sget(r, 65) in van and sget(r, 65).startswith('MID_EV'): plan[l] = sget(r, 65)
                else: md = mood(l); o = VOX[pid][md]; plan[l] = o[cnt[(pid, md)] % len(o)]; cnt[(pid, md)] += 1
                rep[(pid, b.split('_M')[0] if b.startswith('LG_') else b)] += 1
            v = plan[l]
            if sget(r, 65) != v or sget(r, 61) != v: sset(r, 65, v); sset(r, 61, v); ch += 1
            r[53] = 0
        if ch: open(p, 'wb').write(C.compress(M.encode()))
for k, c in sorted(rep.items()): print(c, k)
print('total', sum(rep.values()))
