"""Voice references (ReferenceUSen / ReferenceJPja) of mod-written lines must not point at a story line that carries
a cutscene Event script: the game reads Expression / PartVoice / PartVoiceEffect / LipSync / Event from the referenced
line whenever the line's own value is empty (0xA633A0.., ReferenceJPja fallback), so a facility or hub line with no
Event of its own would run that cutscene's commands (character placement, camera, 会話中断). Every such reference of
Eishet / Yanjin / Gladius / Gilchris / Lechner is moved to one of their voiced story lines that has no Event, no
condition and no reference of its own, chosen by mood."""
import sys, struct, glob, os, re, json, collections, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
SAFE = {'イシエト': dict(h=['MID_BD11_10_m01_003', 'MID_EV12_105_m01_023', 'MID_EV13_032_m01_005', 'MID_SC12_17_m08_003'],
                        n=['MID_EV11_068_m01_003', 'MID_EV12_020_m01_007', 'MID_EV11_051_m01_016'],
                        s=['MID_EV14_055_m01_017', 'MID_EV12_056_m01_008']),
        'ガンシン': dict(h=['MID_SC15_09_m01_003', 'MID_SC15_09_m08_001'], n=['MID_SC15_09_m01_001'], s=['MID_SC15_09_m10_001', 'MID_SC15_09_m10_003']),
        'グラディウス': dict(h=['MID_SC15_08_m01_003', 'MID_SC15_08_m10_003'], n=['MID_SC15_08_m01_002'], s=['MID_SC15_08_m08_003']),
        'ギルキルス': dict(h=['MID_EV20_017_m01_025', 'MID_SC30_03_m15_001'], n=['MID_EV20_017_m01_025', 'MID_SC30_03_m10_002'], s=['MID_SC30_03_m03_001', 'MID_SC30_03_e01_001']),
        'レヒネル': dict(h=['MID_SC14_09_m03_001', 'MID_SC14_09_m04_003'], n=['MID_EV14_023_m01_018', 'MID_SC14_09_m05_003'], s=['MID_EV14_037_m01_015', 'MID_EV_DIE_SC14_09_Lec_001'])}
def mood(lab):
    if re.search(r'Gratitude_(MORE|BIRTHDAY)|Meal_\w+_m01|Likes_\w+_m0[34]|Scout_\w+_m02|LevelUp_Max|ClassChange|Thermae_\w+_(m01_01|m02)|StageAct_\w+_m0[12]|StageWatch_\w+_m01|ArenaTrain_\w+_m0[345]|_Happy|Delight', lab): return 'h'
    if re.search(r'Gratitude_LESS|Meal_\w+_m03|Likes_\w+_m01|Scout_\w+_m0[34]|LevelUp_Min|StageAct_\w+_m04|StageWatch_\w+_m03|ArenaTrain_\w+_m06|_Sad', lab): return 's'
    return 'n'
# vanilla attributes of every label
info = {}
for p in glob.glob(V + 'USen/*.msbt.zst'):
    try: M, _ = msbtx.load(p)
    except Exception: continue
    if not M.atr or len(M.atr_recs[0]) < 74: info.update({l: None for l in M.labels}); continue
    t = bytes(M.atr_tail)
    def g(r, pos):
        o = struct.unpack_from('<I', r, pos)[0] - M._ob; return t[o:t.find(b'\0', o)].decode('utf8', 'replace') if 0 <= o < len(t) else ''
    for l, i in M.labels.items():
        r = M.atr_recs[i]; info[l] = dict(spk=g(r, 12), ev=g(r, 28).strip(), ref=g(r, 65), cond=g(r, 0))
for s, d in SAFE.items():
    for l in sum(d.values(), []):
        x = info[l]; assert x and x['spk'] == s and not x['ev'] and not x['ref'] and not x['cond'], (l, x)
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
            if l in info: continue                                  # vanilla line: untouched
            i = M.labels[l]; r = M.atr_recs[i]; spk = sget(r, 12)
            refs = {sget(r, 65), sget(r, 61)} - {''}
            if not refs or sget(r, 28).strip(): continue            # no reference, or the line has its own Event
            bad = [x for x in refs if (info.get(x) or {}).get('ev') or (info.get(x) or {}).get('cond')]
            if not bad: continue
            if lang == 'USen':
                if spk not in SAFE: plan[l] = None; rep[('no safe line for', spk)] += 1
                else:
                    md = mood(l); o = SAFE[spk][md]; plan[l] = o[cnt[(spk, md)] % len(o)]; cnt[(spk, md)] += 1; rep[(spk, b if not b.startswith('LG_') else 'LG_*')] += 1
            v = plan.get(l)
            if v is None: continue
            sset(r, 65, v); sset(r, 61, v); ch += 1
        if ch: open(p, 'wb').write(C.compress(M.encode()))
for k, c in sorted(rep.items()): print(c, k)
print('total', sum(c for k, c in rep.items() if k[0] in SAFE))
