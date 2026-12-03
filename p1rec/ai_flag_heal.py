"""Enemy AI pass 3 (owner, 2026-11-30: "yes do that" + "add a healing item to every captain and up based on scaling";
main packs only, the no-difficulty packs keep the base game's AI and loadouts).
A. AIフラグ bit 2 (RejectPower0Attack: no 0-damage attacks) on every enemy row (軍 1) of every map file
   (story, side, encounter / skirmish). Traced: Dispos bit 1 -> unit+0x7B8 0x20, read by the target scoring.
B. Captains and up = units with the game's rank skills SID_将星 (General) / SID_大将星 (Commander) or the defeat
   target SID_撃破対象. Monsters / dragon forms skipped (no item use). One healing item in the first free slot,
   not dropped, unless the unit already carries one:
     Part 1 maps SC11-14 _00.._07 -> Vulnerary (20 HP, 3 uses); Part 1 _08+, Part 2 SC30, side SCXX / DB, Part 3
     SC00 _00.._07 -> Concoction (40, 2); Part 3 SC00 _08+ -> Elixir (full, 1). Commanders one tier up.
   A captain without AIフラグ 4 (use healing items, HP <= 74%) gets it, otherwise the item would sit unused.
Logged to p1rec/ai_changes3.json (file, group, idx, pid, field, old, new) for make_nodiff.py. Re-runs start from the
backup in bak_ai3."""
import sys, glob, os, struct, json, shutil, collections, re
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell
from sk import SK
DRY = '--dry' in sys.argv
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; M = G + 'Dispos/'; V = '/home/claude/gd/x/GameData/Dispos/'
B = '/home/claude/p1rec/bak_ai3/'; os.makedirs(B, exist_ok=True)
P = SK(G + 'Person.bin')
HEAL = ['IID_傷薬', 'IID_調合薬', 'IID_特効薬']
HEALS = set(HEAL) | {'IID_隠れ里の秘薬'}
_jl = ['JID_クサリク', 'JID_冥界の柱']           # monster block of the class list (Person 前期デフォルト兵種 order)
MON_START = 'JID_クサリク'
allj = P.get('PID_SC11_04_ウルタンド', 8); MON = set(allj[allj.index(MON_START):]) | {'JID_鎧兵'}
def skills(pid): return (P.get(pid, 13) or []) if pid in P.rows else []
def rank(pid):
    s = skills(pid)
    if 'SID_大将星' in s: return 2
    if 'SID_将星' in s or 'SID_撃破対象' in s: return 1
    return 0
def tier(fn):
    m = re.match(r'SC(\d\d|XX)_(\d\d)', fn)
    if m and m.group(1) in ('11', '12', '13', '14'): return 0 if int(m.group(2)) <= 7 else 1
    if m and m.group(1) == '00': return 1 if int(m.group(2)) <= 7 else 2
    return 1
SKIP = ('GraphicCheck', 'Dummy', 'M000', 'M001', 'T001')
log = []; stats = collections.Counter(); noslot = []; caps = []
files = sorted(set(os.path.basename(f) for d in (V, M) for f in glob.glob(d + '*.bin')))
for fn in files:
    if '_Display' in fn or fn.startswith(SKIP): continue
    NEWF = B + '_new.json'; newf = set(json.load(open(NEWF))) if os.path.exists(NEWF) else set()
    in_pack = os.path.exists(M + fn) and fn not in newf      # files this pass added count as new on every re-run
    if in_pack and not os.path.exists(B + fn): shutil.copy(M + fn, B + fn)
    if not in_pack and not DRY: newf.add(fn); json.dump(sorted(newf), open(NEWF, 'w'))
    src = B + fn if in_pack else V + fn
    K = IsFile(open(src, 'rb').read()); Sc = Schema(K); t = Sc.types[Sc.inst[0]['type']]; rs = t['rs']; F = {f[0]: f for f in t['fields']}
    if 'AIフラグ' not in F: continue
    ch = []
    for lo, nm in K.labels:
        nm = nm if isinstance(nm, str) else K.pstr(nm)
        try: c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; slot = K.target(lo + 0x20)
        except Exception: continue
        if not slot or slot[0] != 'd' or nm == '配置': continue
        for k in range(c):
            o = slot[1] + rs * k; g = lambda f: cell(K, o, F[f])
            if g('軍') != 1: continue
            pid = g('個人'); fa = o + F['AIフラグ'][3]; fl = struct.unpack_from('<I', K.data, fa)[0]; nf = fl | 2
            r = rank(pid); job = P.get(pid, 7) if pid in P.rows else None
            if r and job not in MON:
                its = [g('アイテム' + i) for i in '１２３４５']
                if any(x in HEALS for x in its): stats['captain already has a healing item'] += 1
                elif None not in its: noslot.append((fn, pid)); stats['captain with no free slot'] += 1
                else:
                    j = its.index(None); fld = 'アイテム' + '１２３４５'[j]; iid = HEAL[min(2, tier(fn) + (r == 2))]
                    K.set_ptr(o + F[fld][3], ('s', iid)); ch.append(dict(group=nm, idx=k, pid=pid, field=fld, old=None, new=iid))
                    stats[iid] += 1; caps.append((fn, pid, iid))
                    if not nf & 4: nf |= 4; stats['captain given flag 4'] += 1
            if nf != fl:
                struct.pack_into('<I', K.data, fa, nf); ch.append(dict(group=nm, idx=k, pid=pid, field='AIフラグ', old=fl, new=nf))
                stats['flag 2 added'] += 1
            else: stats['flag already set'] += 1
    if ch:
        if not DRY: open(M + fn, 'wb').write(K.encode())
        log.append(dict(file=fn, new_file=not in_pack, changes=ch))
if not DRY: json.dump(log, open('/home/claude/p1rec/ai_changes3.json', 'w'), ensure_ascii=False, indent=1)
print('files', len(log), '(new to the pack:', sum(1 for f in log if f['new_file']), ')', dict(stats))
print('no free slot:', noslot)
print('captain items by file:', collections.Counter((re.sub(r'_\d\d.*', '', f), i) for f, p, i in caps))
import collections as C; print(C.Counter((p, i) for f, p, i in caps if f.startswith("SC00")).most_common(60))
