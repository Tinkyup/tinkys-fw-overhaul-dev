"""Voice for the mod-written facility lines (bath, theatre act / watch, food-arrival 'likes' lines, gift lines) of the
added units, and repair of voice pointers that cannot play.
How the game finds a line's voice (0x115A770): (1) ReferenceUSen / ReferenceJPja (attribute offsets 65 / 61) -> the
voice of that label; (2) for MID_EV / SC / BD / LevelUp / SV_... labels the cue V_<label>; (3) the PartVoice number
(attribute byte 53) -> V_PTV_<voice>_<NN>. A reference to a MID_MV (movie subtitle) or MID_LGV label gives nothing.
- units with reaction clips (V_PTV): PartVoice number by mood, taken from the clips the game's own lines use for them
- Eishet / Yanjin (no V_PTV clips): reference to one of their short voiced story lines by mood"""
import sys, struct, glob, os, re, json, collections, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
PTV = 'None Greeting1 Greeting2 AfternoonGreeting1 AfternoonGreeting2 NightGreeting1 NightGreeting2 Calling1 Calling2 Calling3 CallingSavior Delight Angry Furious Sorrow Surprise Laughter Thought1 Thought2 Praise Gratitude GreatGratitude Resolve Despair Shock Amaze Bewilderment Contempt Positive Negative Please BringTopics CompileTopics ChangeTopics StartTopics EndTopics Suggestion Reply Yes No Apathy'.split()
d = open(V + 'USen/Msg.msbp', 'rb').read(); assert all(n.encode() + b'\0' in d for n in PTV)
assert d.index(b'None\0Greeting1\0') and b'Yes\0No\0Apathy\0ActJoy\0' in d          # same order as the game's list
PV = json.load(open('/home/claude/work155/partvoice.json'))
WANT = {'h': ['Delight', 'Laughter', 'Praise', 'Gratitude', 'GreatGratitude', 'Positive', 'Yes', 'Resolve'],
        'n': ['Thought1', 'Reply', 'Thought2', 'Yes', 'Positive', 'Suggestion', 'Resolve'],
        's': ['Apathy', 'Sorrow', 'Bewilderment', 'Negative', 'No', 'Despair', 'Contempt', 'Angry']}
REF = {'イシエト': {'h': ['MID_EV14_055_m01_011'], 'n': ['MID_EV11_068_m01_007', 'MID_EV11_068_m01_003'], 's': ['MID_EV14_055_m01_029']},
       'グラディウス': {'h': ['MID_EV14_068_m01_011'], 'n': ['MID_EV14_068_m01_011'], 's': ['MID_EV14_068_m01_011']},
       'ガンシン': {'h': ['MID_EV12_013_m01_014'], 'n': ['MID_EV12_105_m01_001', 'MID_EV12_013_m01_014'], 's': ['MID_EV14_068_m01_017']}}
OK = ('MID_EV', 'MID_SC', 'MID_SE_', 'MID_NR_', 'MID_LevelUp_', 'MID_Skill_LevelUp_', 'MID_SV_ClassChange_', 'MID_DIE_', 'MID_RETREAT_', 'MID_BD', 'MID_WD', 'MID_SV_', 'MID_GM')
def mood(b, l):
    if b == 'Thermae': return 'h' if re.search(r'_m01_01$|_m02_', l) else 'n'
    if b == 'Stage_Act': return {'m01': 'h', 'm02': 'h', 'm03': 'n', 'm04': 's'}[re.search(r'_(m0\d)_', l).group(1)]
    if b == 'Stage_Watch': return {'m01': 'h', 'm02': 'n', 'm03': 's'}[re.search(r'_(m0\d)_', l).group(1)]
    if b == 'LikesDislikes': return {'m01': 's', 'm02': 'n', 'm03': 'h', 'm04': 'h'}[l[-3:]]
    if b == 'Meal': return {'m01': 'h', 'm02': 'n', 'm03': 's'}[re.search(r'_(m0\d)_', l).group(1)]
    if b == 'GiftReaction': return 'h' if re.search('MORE|BIRTHDAY', l) else 's' if 'LESS' in l else 'n'
    return 'n'
FILL = ('Thermae', 'Stage_Act', 'Stage_Watch', 'LikesDislikes', 'GiftReaction', 'Meal')
van = set()
for p in glob.glob(V + 'USen/*.msbt.zst'):
    try: van |= set(msbtx.load(p)[0].labels)
    except Exception: pass
rep = collections.Counter(); plan = {}                       # plan[label] = ('ref', label) / ('ptv', n)  - decided on USen, reused for CNzh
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
            i = M.labels[l]; r = M.atr_recs[i]
            if not M.texts[i].split(b'\0')[0]: continue
            ref = sget(r, 65); pid = sget(r, 12)
            bad = bool(ref) and not (ref.startswith(OK) and ref in van)
            need = bad or (b in FILL and not ref and r[53] == 0)
            if not need or not pid: continue
            if lang == 'USen':
                md = mood(b, l)
                if pid in REF: o = REF[pid][md]; plan[l] = ('ref', o[cnt[(pid, md)] % len(o)])
                else:
                    have = PV.get(pid) or []
                    o = [x for x in WANT[md] if x in have] or [x for x in WANT['n'] if x in have]
                    plan[l] = ('ptv', PTV.index(o[cnt[(pid, md)] % len(o)])) if o else None
                cnt[(pid, md)] += 1
                rep[(b, 'bad pointer replaced' if bad else 'voice added') if plan[l] else (b, 'no clip exists: ' + pid)] += 1
            a = plan.get(l)
            if not a:
                if bad: sset(r, 65, ''); sset(r, 61, ''); ch += 1
                continue
            if a[0] == 'ref': sset(r, 65, a[1]); sset(r, 61, a[1]); r[53] = 0
            else: sset(r, 65, ''); sset(r, 61, ''); r[53] = a[1]
            ch += 1
        if ch: open(p, 'wb').write(C.compress(M.encode()))
for k, c in sorted(rep.items()): print(c, k)
