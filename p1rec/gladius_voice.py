"""Owner 2026-12-04 (Gladius recruit plan): Gladius's mod-written lines play his own reaction clips.
facility_voice.py (2026-11-28) treated him as a unit without reaction clips and pointed his lines at the story line
MID_EV14_068_m01_011 ("Hmmm.") through ReferenceUSen / ReferenceJPja (attribute offsets 65 / 61). The update's voice data
(Sound/Data/Voice/data_sound_V_System_101-125.elf.zst) has V_PTV_Gra0_01 .. V_PTV_Gra0_40, i.e. every PartVoice number.
Here every mod-written line (label not in the update's own Msg) with speaker グラディウス (attribute offset 12) whose
reference is that story line, or which has no voice at all (no reference, PartVoice 0), gets the reference cleared and a
PartVoice number (attribute byte 53) by mood (defeat / retreat lines 's'), with facility_voice.py's mood table and mood order (the PTV
name list is the game's, checked there against Msg.msbp). Which clip carries which mood is taken from the names, as for
the other units; the clips were not listened to. USen decides, CNzh gets the same numbers.
Backups bak_gladius_voice/<lang>/ of every file it changes, before the first run; idempotent (writes only on change)."""
import sys, struct, glob, os, re, shutil, collections, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; BK = '/home/claude/p1rec/bak_gladius_voice/'
C = zstandard.ZstdCompressor(level=19)
PTV = 'None Greeting1 Greeting2 AfternoonGreeting1 AfternoonGreeting2 NightGreeting1 NightGreeting2 Calling1 Calling2 Calling3 CallingSavior Delight Angry Furious Sorrow Surprise Laughter Thought1 Thought2 Praise Gratitude GreatGratitude Resolve Despair Shock Amaze Bewilderment Contempt Positive Negative Please BringTopics CompileTopics ChangeTopics StartTopics EndTopics Suggestion Reply Yes No Apathy'.split()
assert len(PTV) == 41
WANT = {'h': ['Delight', 'Laughter', 'Praise', 'Gratitude', 'GreatGratitude', 'Positive', 'Yes', 'Resolve'],
        'n': ['Thought1', 'Reply', 'Thought2', 'Yes', 'Positive', 'Suggestion', 'Resolve'],
        's': ['Apathy', 'Sorrow', 'Bewilderment', 'Negative', 'No', 'Despair', 'Contempt', 'Angry']}
def mood(b, l):                                    # as facility_voice.py
    if b == 'Thermae': return 'h' if re.search(r'_m01_01$|_m02_', l) else 'n'
    if b == 'Stage_Act': return {'m01': 'h', 'm02': 'h', 'm03': 'n', 'm04': 's'}[re.search(r'_(m0\d)_', l).group(1)]
    if b == 'Stage_Watch': return {'m01': 'h', 'm02': 'n', 'm03': 's'}[re.search(r'_(m0\d)_', l).group(1)]
    if b == 'LikesDislikes': return {'m01': 's', 'm02': 'n', 'm03': 'h', 'm04': 'h'}[l[-3:]]
    if b == 'Meal': return {'m01': 'h', 'm02': 'n', 'm03': 's'}[re.search(r'_(m0\d)_', l).group(1)]
    if b == 'GiftReaction': return 'h' if re.search('MORE|BIRTHDAY', l) else 's' if 'LESS' in l else 'n'
    if b in ('Die', 'Retreat'): return 's'
    return 'n'
PID, OLD = 'グラディウス', 'MID_EV14_068_m01_011'
van = set()
for vp in glob.glob('/mnt/user-data/uploads/131072/romfs/Msg/USen/*.msbt.zst'):
    try: van |= set(msbtx.load(vp)[0].labels)
    except Exception: pass
assert len(van) > 50000, len(van)
def attrs(M, r):
    t = bytes(M.atr_tail)
    def g(pos):
        o = struct.unpack_from('<I', r, pos)[0] - M._ob; return t[o:t.find(b'\0', o)].decode('utf8', 'replace') if 0 <= o < len(t) else ''
    return g(12), g(65), g(61), r[53]
CACHE = {}; plan = {}; cnt = collections.Counter(); rep = collections.Counter()
for lang in ('USen', 'CNzh'):
    for p in sorted(glob.glob(G + lang + '/*.msbt.zst')):
        b = os.path.basename(p)[:-9]; M, _ = msbtx.load(p)
        if not M.atr or len(M.atr_recs[0]) < 74: continue
        def sget(r, pos):
            t = bytes(M.atr_tail); o = struct.unpack_from('<I', r, pos)[0] - M._ob; return t[o:t.find(b'\0', o)].decode('utf8', 'replace') if 0 <= o < len(t) else ''
        def sset(r, pos, val):
            if sget(r, pos) == val: return
            off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', r, pos, off)
        ch = 0
        for l in sorted(M.labels):
            r = M.atr_recs[M.labels[l]]
            if sget(r, 12) != PID: continue
            if lang == 'USen' and l not in plan and l not in van and M.texts[M.labels[l]].split(b'\0')[0]:
                bp = BK + lang + '/' + os.path.basename(p)          # decide from the state before this script
                if os.path.exists(bp):
                    M0 = CACHE[bp] if bp in CACHE else CACHE.setdefault(bp, msbtx.load(bp)[0]); _, ref, refj, pv = attrs(M0, M0.atr_recs[M0.labels[l]])
                else: ref, refj, pv = sget(r, 65), sget(r, 61), r[53]
                if ref == OLD or (not ref and not refj and pv == 0):
                    md = mood(b, l); o = WANT[md]; plan[l] = PTV.index(o[cnt[md] % len(o)]); cnt[md] += 1
            if l not in plan: continue
            if sget(r, 65) or sget(r, 61) or r[53] != plan[l]:
                if not os.path.exists(BK + lang + '/' + os.path.basename(p)):
                    os.makedirs(BK + lang, exist_ok=True); shutil.copy(p, BK + lang + '/' + os.path.basename(p))
                sset(r, 65, ''); sset(r, 61, ''); r[53] = plan[l]; ch += 1
            rep[(lang, b)] += 1
        if ch: open(p, 'wb').write(C.compress(M.encode()))
for k, c in sorted(rep.items()): print(c, k)
print('lines', len(plan), 'by mood', dict(cnt))
# check: in the changed files only those labels' attributes changed, texts unchanged
for lang in ('USen', 'CNzh'):
    for bp in sorted(glob.glob(BK + lang + '/*.msbt.zst')):
        M0, _ = msbtx.load(bp); M, _ = msbtx.load(G + lang + '/' + os.path.basename(bp))
        assert set(M.labels) == set(M0.labels) and all(bytes(M.texts[M.labels[l]]) == bytes(M0.texts[M0.labels[l]]) for l in M.labels)
        d = [l for l in M.labels if bytes(M.atr_recs[M.labels[l]])[53] != bytes(M0.atr_recs[M0.labels[l]])[53]]
        assert set(d) <= set(plan), set(d) - set(plan)
