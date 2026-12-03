"""Shenlo / Churness / Chiara (Churness and Chiara have one voiced line each, used on bad-outcome lines only; their other lines stay silent): every mod-written spoken line of theirs gets a voice that can play - a reference (attribute
offsets 61 / 65) to one of their own voiced story lines, by mood; lines that are a story line word for word point
at that line. Neither has reaction clips (V_PTV), so references are the only source."""
import sys, struct, glob, os, re, collections, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
VOX = {'シンラ': dict(n=['MID_EV12_013_m01_020', 'MID_SC15_11_m04_001'], h=['MID_SC15_11_m06_001', 'MID_SC00_13_m09_002'], s=['MID_RETREAT_Shi0_01', 'MID_SC00_13_m05_001']),
       'チルネシュ': dict(n=[], h=[], s=['MID_EV_DIE_SC00_08_Cir_001']),
       'チェイエン': dict(n=[], h=[], s=['MID_EV_DIE_SC00_08_Che_001'])}
EXACT = {'MID_LevelUp_Shi0_00': 'MID_SC15_11_m06_001', 'MID_LevelUp_Max_Shi0_00': 'MID_SC00_13_m09_002', 'MID_LevelUp_Min_Shi0_00': 'MID_DIE_Shi0_01',
         'MID_SV_ArenaTrain_Shi_m05_01': 'MID_SC15_11_m06_001', 'MID_SV_ArenaTrain_Shi_m03_01': 'MID_SC00_13_m09_002', 'MID_SV_ArenaTrain_Shi_m06_01': 'MID_EV_DIE_SC00_13_Shi_001',
         'MID_LevelUp_Min_Cir0_00': 'MID_EV_DIE_SC00_08_Cir_001', 'MID_LevelUp_Min_Che0_00': 'MID_EV_DIE_SC00_08_Che_001'}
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
# every voice source: no cutscene Event, no condition, no reference of its own
_bad = []
for p in glob.glob(V + 'USen/*.msbt.zst'):
    try: M, _ = msbtx.load(p)
    except Exception: continue
    if not M.atr or len(M.atr_recs[0]) < 74: continue
    t_ = bytes(M.atr_tail)
    def g_(r, pos):
        o = struct.unpack_from('<I', r, pos)[0] - M._ob; return t_[o:t_.find(b'\0', o)].decode('utf8', 'replace') if 0 <= o < len(t_) else ''
    for l in set(sum([sum(d.values(), []) for d in VOX.values()], [])) | set(EXACT.values()):
        if l in M.labels:
            r = M.atr_recs[M.labels[l]]
            if g_(r, 28).strip() or g_(r, 0) or g_(r, 65): _bad.append(l)
assert not _bad, _bad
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
                elif sget(r, 65) in van: plan[l] = sget(r, 65)
                else:
                    md = mood(l); o = VOX[pid][md]; plan[l] = o[cnt[(pid, md)] % len(o)] if o else None; cnt[(pid, md)] += 1
                rep[(pid, b.split('_M')[0] if b.startswith('LG_') else b)] += 1
            v = plan.get(l)
            if v is None: continue
            if sget(r, 65) != v or sget(r, 61) != v: sset(r, 65, v); sset(r, 61, v); ch += 1
            r[53] = 0
        if ch: open(p, 'wb').write(C.compress(M.encode()))
for k, c in sorted(rep.items()): print(c, k)
print('total', sum(rep.values()))
