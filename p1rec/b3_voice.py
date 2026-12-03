"""Baozi / Dyan / Orpheus: every mod-written spoken line gets a voice that can play - a reference to one of the
unit own voiced story or battle lines, by mood (c5_voice.py with the three swapped in). Orpheus has no usable
voiced line (his four are a recording played by cutscene events), so he stays silent."""
import sys, struct, glob, os, re, collections, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
VOX = {'ヒョウシ': dict(n=['MID_EV12_039_m01_014', 'MID_BD12_11_m02_001'], h=['MID_BD12_11_m01_001', 'MID_EV12_015_m01_020'], s=['MID_DIE_Hyo0_01', 'MID_BD12_11_m03_001', 'MID_RETREAT_Hyo0_01']),
       'ダヤン': dict(n=['MID_EV13_001_m01_020', 'MID_EV13_002_m01_022'], h=['MID_SC13_13_m06_001', 'MID_SC13_01_m04_002', 'MID_SC13_13_m01_002'], s=['MID_RETREAT_Day0_01', 'MID_EV_DIE_SC13_13_Day_001', 'MID_DIE_Day0_01']),
       'オルフェウス': dict(n=[], h=[], s=[])}
EXACT = {'MID_LevelUp_Min_Hyo0_00': 'MID_DIE_Hyo0_01', 'MID_SV_StageAct_Hyo_m04_01': 'MID_DIE_Hyo0_01', 'MID_SV_ArenaTrain_Hyo_m01_01': 'MID_BD12_11_m01_001', 'MID_SV_ArenaTrain_Hyo_m06_01': 'MID_BD12_11_m03_001',
         'MID_LevelUp_Min_Day0_00': 'MID_RETREAT_Day0_01', 'MID_SV_ArenaTrain_Day_m06_01': 'MID_RETREAT_Day0_01', 'MID_LevelUp_Max_Day0_00': 'MID_SC13_01_m04_002', 'MID_SV_ArenaTrain_Day_m05_01': 'MID_SC13_01_m04_002',
         'MID_SV_ClassChange_Day0_01': 'MID_SC13_01_m04_001', 'MID_LevelUp_Day0_01': 'MID_SC13_13_m06_001', 'MID_SV_StageAct_Day_m04_01': 'MID_EV_DIE_SC13_13_Day_001', 'MID_SV_Serve_Day_m05_01': 'MID_EV_DIE_SC13_13_Day_001'}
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
