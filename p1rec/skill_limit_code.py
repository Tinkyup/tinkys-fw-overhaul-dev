"""Owner 2026-12-07 ("analyze this increased skill limit patch and work the code into my mod so the mod's skill limit is also increased").
Third-party patch "skill_limit" (GPL-3.0; its word lists, LICENSE and notes are in p1rec/skill_limit/, data only, none of its scripts
run): skill index 12 -> 15 bits (4096 -> 32768 skills). Handle: index 0-14, modifier 15-21, stack 22-26, counter 27-31 (were 0-11 /
12-18 / 19-23 / 24-28); has-skill bitset word = index >> 5 up to 1024 words; saves keep the vanilla format.
1. its 4655 words go into the base IPS, except 8 that undying_stock_code.py has replaced (that script moved the same masks; see 2);
2. our own skill-index masks (and #0xfff -> #0x7fff, 27 words, by owner script). The 7 masks of OTHER are hash-bucket lookups (12 bits
   of a name hash), not skills: unchanged;
3. Gentler Burst for Normal Units: its has-skill test ubfx #5,#7 -> #5,#10 (it needs the base mod).
RUN LAST: after ANY other code script. Those scripts still write #0xfff. '--check' (called by package.sh) fails if this was forgotten.
Records bak_skilllimit/written.json (only the words of 1 that no other script owns), first-run IPS backups bak_skilllimit/."""
import os, sys, json, struct, shutil, glob
HERE = '/home/claude/p1rec/'; R = '/home/claude/out143/04007EF01F8AE000/'; BK = HERE + 'bak_skilllimit/'; CHECK = '--check' in sys.argv
BP = glob.glob(R + 'Mods/exefs/*.ips')[0]; GP = glob.glob(R + 'Gentler Burst for Normal Units/exefs/*.ips')[0]
mem = open('/home/claude/exefs/main.mem', 'rb').read(); g = lambda a: struct.unpack_from('<I', mem, a)[0]
W = {}
for f in sorted(glob.glob(HERE + 'skill_limit/*.json')):
    for e in json.load(open(f, encoding='utf-8')):
        a = int(e['addr'], 0) - 0x7100000000; v = (int(e['old'], 0), int(e['new'], 0)); assert W.get(a, v) == v and g(a) == v[0], hex(a); W[a] = v
assert len(W) == 4655
OWN = {'reqmerge': 2, 'undyingstock': 8, 'pslots': 3, 'abilview': 1, 'react': 2, 'tierdrop': 4, 'blinkmove': 1, 'redirect': 3, 'beckon': 2, 'closecall': 1, 'spread': 1, 'keepgear': 1, 'warcrytaunt': 9, 'repairhammer': 5, 'shieldfacing': 1}
OTHER = {'ocycle': 1, 'pswoutc': 3, 'gateeishet': 3}
def load(p):
    c = open(p, 'rb').read(); q = 5; r = {}; assert c[:5] == b'IPS32'
    while c[q:q + 4] != b'EEOF': a, n = struct.unpack_from('>IH', c, q); q += 6; r[a] = bytearray(c[q:q + n]); q += n
    return r
def save(p, r):
    o = bytearray(b'IPS32')
    for a in sorted(r): o += struct.pack('>IH', a, len(r[a])) + bytes(r[a])
    open(p, 'wb').write(bytes(o + b'EEOF'))
def mask(w):   # and / ands / tst (immediate): 12 -> low-12 mask, 15 -> low-15 mask, else None
    if w & 0x1F800000 != 0x12000000 or (w >> 29) & 3 not in (0, 3) or (w >> 16) & 0x3F: return None
    return {(w >> 31, 11): 12, (w >> 31, 14): 15}.get(((w >> 22) & 1, (w >> 10) & 0x3F))
assert mask(0x12002d08) == 12 and mask(0x92402d09) == 12 and mask(0x12003908) == 15 and mask(0x72002f3b) == 12
own = {}
for f in glob.glob(HERE + 'bak_*/written.json'):
    L = json.load(open(f)); t = f.split('/')[-2][4:]
    if t != 'skilllimit' and isinstance(L, list): own.update({a: t for a in L if isinstance(a, int)})
RECS = load(BP); mine = set(json.load(open(BK + 'written.json'))) if os.path.exists(BK + 'written.json') else set()
words = {a + k: (a, k) for a, v in RECS.items() for k in range(0, len(v) - 3, 4) if (a + k) % 4 == 0 and a + k < 0x1a45100}
todo, cnt = [], {}
for o, (a, k) in words.items():
    if o - 0x100 in W and (o in mine or o not in own): continue
    m = mask(struct.unpack_from('<I', RECS[a], k)[0])
    if m is None: continue
    t = own.get(o)
    if t in OTHER and m == 12: cnt[t] = cnt.get(t, 0) + 1; continue
    if t not in OWN:
        assert m != 12, ('unknown #0xfff mask in the IPS: skill index or not? add its script to OWN / OTHER', hex(o - 0x100), t); continue
    cnt[t] = cnt.get(t, 0) + 1
    if m == 12: todo.append((a, k))
assert cnt == {**OWN, **OTHER}, cnt
taken = {a for a in W if a + 0x100 in words and a + 0x100 not in mine}
missing = [a for a, (o, n) in W.items() if a not in taken and (a + 0x100 not in words or struct.unpack_from('<I', RECS[words[a + 0x100][0]], words[a + 0x100][1])[0] != n)]
assert len(taken) == 8 and all(own.get(a + 0x100) == 'undyingstock' for a in taken), [(hex(a), own.get(a + 0x100)) for a in taken]
GB = load(GP); gw = [(a, k) for a, v in GB.items() for k in range(0, len(v) - 3, 4) if struct.unpack_from('<I', v, k)[0] & 0xFFFFFC00 in (0xD3452C00, 0xD3453800)]; assert len(gw) == 1
gold = struct.unpack_from('<I', GB[gw[0][0]], gw[0][1])[0] & 0xFC00 == 0x2C00
if CHECK:
    if todo or missing or gold: sys.exit('skill_limit_code.py must run after the other code scripts: own masks %d, words %d, burst %s' % (len(todo), len(missing), gold))
    print('skill limit: ok'); sys.exit(0)
os.makedirs(BK, exist_ok=True)
for p, n in ((BP, 'base.ips'), (GP, 'gentler.ips')):
    if not os.path.exists(BK + n): shutil.copy(p, BK + n)
for a, k in todo: w = struct.unpack_from('<I', RECS[a], k)[0]; struct.pack_into('<I', RECS[a], k, w & ~0xFC00 | 14 << 10)
for a, (o, n) in W.items():
    if a not in taken: RECS[a + 0x100] = bytearray(struct.pack('<I', n))
save(BP, RECS); json.dump(sorted(a + 0x100 for a in W if a not in taken), open(BK + 'written.json', 'w'))
if gold: a, k = gw[0]; w = struct.unpack_from('<I', GB[a], k)[0]; struct.pack_into('<I', GB[a], k, w & ~0xFC00 | 14 << 10); save(GP, GB)
print('words', len(W) - len(taken), 'left to undying_stock', len(taken), 'own masks widened', len(todo), 'burst', gold)
