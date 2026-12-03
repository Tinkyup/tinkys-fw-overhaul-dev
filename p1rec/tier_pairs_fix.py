"""+ tiers of the added kits must replace their base: the game drops X when the unit learns X＋ only if both share
名前, X＋ has the higher 習得優先 and 引数 MID_Plus (the '+' is printed through an argument tag in the name text).
Fixed pairs: Price in Flesh (Gilchris), Play with Prey (Lechner), Undertow / Unbroken Core (Eishet), Ember Mark
(Yanjin). Base names get the argument tag the game's own tiered names carry (also Reversing Palm, which lacked it)."""
import sys, zstandard; sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
S = SK(R + 'GameData/Skill.bin')
PAIRS = ['SID_FW_血の代償', 'SID_FW_弄び', 'SID_FW_引潮', 'SID_FW_不壊の核', 'SID_FW_燼印']
names = set()
for b in PAIRS:
    p = b + '＋'
    S.sptr(p, 0, S.get(b, 0)); S.sptr(p, 1, 'MID_Plus')
    S.num(b, 12, 1); S.num(p, 12, 2); S.num(b, 15, 200); S.num(p, 15, 210)
    names.add(S.get(b, 0))
names.add('MSID_FW_RevPalm')
S.save(R + 'GameData/Skill.bin'); S = SK(R + 'GameData/Skill.bin')
for b in PAIRS: print(b, [(j, S.get(b, j), S.get(b + '＋', j)) for j in (0, 1, 12, 15)])
TAG = b'\x0e\x01\x00\x00\x00\x00\x00'
C = zstandard.ZstdCompressor(level=19)
for lang in ('USen', 'CNzh'):
    p = R + f'Msg/{lang}/Skill.msbt.zst'; M, _ = msbtx.load(p)
    for l in sorted(names):
        t = bytes(M.texts[M.labels[l]])
        if TAG not in t: M.texts[M.labels[l]] = t.rstrip(b'\x00') + TAG + b'\x00'
        print(lang, l, bytes(M.texts[M.labels[l]]))
    open(p, 'wb').write(C.compress(M.encode()))
