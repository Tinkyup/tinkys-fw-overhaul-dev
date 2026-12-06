"""Orpheus reaction clips made from his own voiced story lines (owner 2026-12-06: "locate Orpheus voice audio files and
generate new ones as voice lines using the base game audio as the base").
Found: the sound data (data_sound_V_System_151-175.elf) has his 40 cues V_PTV_Orp0_01 .. _40 (same record layout as
Anna's), but no audio exists for them in the base game or the update (stream/V_*/V/*/PTV has no Orp0 folder, and no
lipsync either). His only recorded lines are the four of cutscene EV18_037 (his message to Anatolia):
MID_EV18_037_m01_025 / 026 / 029 / 030, EN and JP (base romfs Sound/stream/V_EN|V_JP/V/<lang>/MID/EV18/037/).
This script cuts six phrases per language at the pauses (found by loudness; listed below with the text they match), leaves
out the parts naming Anatolia, Nuwa and Solomon, and writes all 40 numbered clips (each number gets one phrase by its mood
name, table MOOD) as Switch OPUS files (orpvoice/swopus.py, header copied from the source line) plus a lip-sync file
(time / mouth pairs every 40 ms, values from loudness: v = 0.789 * rms + 0.049, fitted on 1780 frames of the game's own PTV
clips, corr 0.77), into Mods/romfs/Sound/stream/V_<L>/V/<L>/PTV/Orp0/ and Mods/romfs/Sound/lipsync/V/<L>/PTV/Orp0/.
Loudness: each phrase is scaled so its RMS over voiced frames matches the median of the game's own PTV clips (sample of
200 per language), peak limited to 0.89.
The file path for a cue is taken from the game's own layout (every unit's PTV audio sits at that path under its cue name);
the path builder was not traced in code.
Writes WAV previews to /home/claude/deliver195/orpheus voice preview/ (not part of the pack). Rebuilds everything each run."""
import sys, os, glob, struct, shutil, random, numpy as np
sys.path.insert(0, '/home/claude/orpvoice')
from swopus import decode, encode, wav
BASE = "/mnt/c/Switch/Fire Emblem Fortune's Weave/base/romfs/Sound/"
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Sound/'
PREV = '/home/claude/deliver195/orpheus voice preview/'
SR = 48000
# phrase -> (line, start s, end s) per language; times from the pause scan (10 ms frames, 6 % of peak, gaps < 120 ms merged)
PH = {
    'EN': {'intro':   ('026', 0.10, 1.35),   # "My name is Orpheus."
           'hope':    ('025', 2.03, 4.25),   # "I hope your journey has been safe thus far."
           'listen':  ('025', 0.10, 1.42),   # "If you are listening to this,"
           'wait':    ('029', 3.73, 5.58),   # "I will continue to wait for you."
           'think':   ('030', 0.09, 0.92),   # "Waiting for..."
           'longing': ('030', 1.78, 2.58)},  # "when you come..."
    'JP': {'intro':   ('026', 0.09, 1.40),   # 僕の名はオルフェウス。
           'hope':    ('025', 2.76, 4.89),   # 無事に旅立つことができたのだろうか。
           'listen':  ('025', 0.08, 1.75),   # これを聞いているということは
           'wait':    ('029', 4.77, 5.73),   # 僕は待っている。
           'think':   ('030', 0.10, 1.14),   # 君がここへ……
           'longing': ('026', 5.05, 7.73)},  # 僕は君のことをずっと待っていた。
}
PTV = 'None Greeting1 Greeting2 AfternoonGreeting1 AfternoonGreeting2 NightGreeting1 NightGreeting2 Calling1 Calling2 Calling3 CallingSavior Delight Angry Furious Sorrow Surprise Laughter Thought1 Thought2 Praise Gratitude GreatGratitude Resolve Despair Shock Amaze Bewilderment Contempt Positive Negative Please BringTopics CompileTopics ChangeTopics StartTopics EndTopics Suggestion Reply Yes No Apathy'.split()
assert len(PTV) == 41
MOOD = {1: 'intro', 2: 'hope', 3: 'intro', 4: 'hope', 5: 'intro', 6: 'hope', 7: 'listen', 8: 'listen', 9: 'listen', 10: 'listen',
        11: 'hope', 12: 'wait', 13: 'wait', 14: 'think', 15: 'listen', 16: 'hope', 17: 'think', 18: 'longing', 19: 'hope',
        20: 'hope', 21: 'hope', 22: 'wait', 23: 'longing', 24: 'listen', 25: 'listen', 26: 'think', 27: 'wait', 28: 'wait',
        29: 'think', 30: 'listen', 31: 'listen', 32: 'think', 33: 'listen', 34: 'listen', 35: 'wait', 36: 'hope', 37: 'wait',
        38: 'wait', 39: 'think', 40: 'longing'}
assert sorted(MOOD) == list(range(1, 41))
def src(lang, n):
    return glob.glob(BASE + 'stream/V_%s/V/%s/MID/EV18/037/V_%s_MID_EV18_037_m01_%s.opus' % (lang, lang, lang, n))[0]
def voiced_rms(x):
    f = x[:len(x) // 480 * 480].reshape(-1, 480); r = np.sqrt((f ** 2).mean(1)); return np.sqrt(np.mean(r[r > r.max() * 0.1] ** 2))
def ref_level(lang):
    fs = sorted(glob.glob(BASE + 'stream/V_%s/V/%s/PTV/*/V_%s_PTV_*.opus' % (lang, lang, lang)))
    random.Random(1).shuffle(fs); v = []
    for f in fs[:200]:
        x = decode(open(f, 'rb').read())[0][:, 0].astype(float) / 32768; v.append(voiced_rms(x))
    return float(np.median(v))
def lips(x):
    n = max(1, int(len(x) / SR / 0.04) - 1); out = []
    for k in range(n):
        w = x[int(k * 0.04 * SR):int(k * 0.04 * SR) + 1920]; r = float(np.sqrt(np.mean(w ** 2))) if len(w) else 0.0
        out += [k * 0.04, min(0.28, max(0.0, 0.789 * r + 0.049)) if r > 0.003 else 0.0]
    return struct.pack('<%df' % len(out), *out)
for d in (OUT + 'stream/V_EN/V/EN/PTV/Orp0', OUT + 'stream/V_JP/V/JP/PTV/Orp0', OUT + 'lipsync/V/EN/PTV/Orp0', OUT + 'lipsync/V/JP/PTV/Orp0'):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
shutil.rmtree(PREV, ignore_errors=True); os.makedirs(PREV)
for lang in ('EN', 'JP'):
    ref = ref_level(lang); clips = {}
    for name, (n, a, b) in PH[lang].items():
        t = open(src(lang, n), 'rb').read(); pcm, h = decode(t); assert h['sr'] == SR and h['ch'] == 1
        x = pcm[:, 0].astype(float) / 32768
        s, e = max(0, int((a - 0.06) * SR)), min(len(x), int((b + 0.12) * SR)); y = x[s:e].copy()
        fi, fo = int(0.01 * SR), int(0.04 * SR); y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo)
        g = ref / voiced_rms(y); y *= g
        pk = np.abs(y).max()
        if pk > 0.89: y *= 0.89 / pk
        y16 = np.round(y * 32767).astype(np.int16).reshape(-1, 1)
        ops = encode(y16, t); back = decode(ops)[0]
        assert abs(len(back) - len(y16)) <= 960 * 2, (len(back), len(y16))
        clips[name] = (ops, lips(y), len(y16) / SR, g)
        wav(PREV + '%s %s.wav' % (lang, name), y16, SR)
    for num, name in MOOD.items():
        ops, lp, dur, g = clips[name]
        open(OUT + 'stream/V_%s/V/%s/PTV/Orp0/V_%s_PTV_Orp0_%02d.opus' % (lang, lang, lang, num), 'wb').write(ops)
        open(OUT + 'lipsync/V/%s/PTV/Orp0/V_%s_PTV_Orp0_%02d.lips' % (lang, lang, num), 'wb').write(lp)
    print(lang, 'reference rms %.4f' % ref, ' '.join('%s %.2fs x%.2f' % (k, v[2], v[3]) for k, v in clips.items()))
open(PREV + 'clip numbers.txt', 'w').write('\n'.join('%02d %-18s %s' % (k, PTV[k], v) for k, v in MOOD.items()) + '\n')
print('written: 40 clips + 40 lip-sync files per language; previews in', PREV)
