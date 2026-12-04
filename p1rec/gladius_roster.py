"""Owner 2026-12-04 (Gladius recruit plan): roster career lines. MID_Roster_Career_Gra_005 said he defeats the young Leda;
in the game (1_LED_c04, MID_EV14_068_m01_001 / 008 / 009 / 014) the one he beats and tells to keep improving is
Bertrand, the White-Maned Demon. Line 003 also names the alias he fights under (MPID_Gruadin Cruaidín / 古鲁金).
Backups bak_gladius_roster/ before the first run; idempotent."""
import sys, os, shutil, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; BK = '/home/claude/p1rec/bak_gladius_roster/'
if not os.path.isdir(BK):
    for lang in ('USen', 'CNzh'): os.makedirs(BK + lang); shutil.copy(R + lang + '/Roster.msbt.zst', BK + lang + '/Roster.msbt.zst')
NEW = {'MID_Roster_Career_Gra_003': ('Enters the Heroic Games at Dagsion as Cruaidín.', '以古鲁金之名参加鞑古席翁大剑斗祭。'),
       'MID_Roster_Career_Gra_005': ('Defeats the young Bertrand and tells him to keep\nhoning his skills.', '击败年轻的贝特兰，叮嘱他继续磨练武艺。')}
C = zstandard.ZstdCompressor(level=19)
for i, lang in enumerate(('USen', 'CNzh')):
    fn = R + lang + '/Roster.msbt.zst'; M, _ = msbtx.load(fn); ch = False
    for lab, v in NEW.items():
        b = (v[i] + '\x00').encode()
        if bytes(M.texts[M.labels[lab]]) != b: M.texts[M.labels[lab]] = b; ch = True
    if ch: open(fn, 'wb').write(C.compress(M.encode()))
    M0, _ = msbtx.load(BK + lang + '/Roster.msbt.zst'); M, _ = msbtx.load(fn)
    d = sorted(l for l in M.labels if bytes(M.texts[M.labels[l]]) != bytes(M0.texts[M0.labels[l]]))
    assert set(M.labels) == set(M0.labels) and d == sorted(NEW), d
    for l in d: print(lang, l, bytes(M0.texts[M0.labels[l]]).decode().rstrip('\x00').replace('\n', ' '), '->', bytes(M.texts[M.labels[l]]).decode().rstrip('\x00').replace('\n', ' '))
