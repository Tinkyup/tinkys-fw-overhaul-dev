"""Owner 2026-12-02: Lyrah's own lines showed Raksha's name and portrait. Speaker field 3 'ライラー' resolves to
PID_ライラー (the story's Raksha; Profile PRF_ライラー switches to MPID_Laksa / Raksha's look by AID_ラクシャ). Every
speaker value in the game's messages is a Person key without 'PID_'. This sets field 3 to 'FW_ライラー' (PID_FW_ライラー:
MPID_Lyra, PRF_FW_ライラー without condition, AID_FW_ライラー) on every message entry that is not the game's own entry
with that speaker.
2026-12-03 (owner: Lyrah's defeat/retreat line shows Raksha's portrait): the recruit PID_FW_ライラー's voice resolves to
Lyr0 (容姿情報 FID_ライラー), so the defeat code (0x98AF70 -> 0x98B220) uses the GAME entries MID_DIE_Lyr0_01 and
MID_RETREAT_Lyr0_01 in Die.msbt. FORCE lists game entries that are switched anyway (attribute 3 only, texts unchanged,
USen and CNzh). NEVER lists entries that are never switched: MID_EV_DIE_SC00_14_Lyr_001 (story event line) stays
'ライラー' even if msg_in is missing.
Backups p1rec/bak_lyrspk/<lang>_<file> (Die: first written 2026-12-03, state before the FORCE change). Idempotent: a
file is written only when an entry still has 'ライラー' and is selected. Run after hub29.py / build_sl_msgs.py /
sl_text.py."""
import sys, glob, os, struct, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'; BK = '/home/claude/p1rec/bak_lyrspk/'
C = zstandard.ZstdCompressor(level=19); OLD, NEW = 'ライラー', 'FW_ライラー'
FORCE = {'Die.msbt.zst': {'MID_DIE_Lyr0_01', 'MID_RETREAT_Lyr0_01'}}
NEVER = {'Die.msbt.zst': {'MID_EV_DIE_SC00_14_Lyr_001'}}
def fget(M, i, n):
    o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; t = bytes(M.atr_tail)
    return t[o:t.find(b'\0', o)].decode('utf8', 'replace') if 0 <= o < len(t) else ''
def fset(M, i, n, val):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
def state(M):
    return {l: (bytes(M.texts[i]), tuple(fget(M, i, n) for n in range(len(M.atr_pos)))) for l, i in M.labels.items()}
tot = 0
for lang in ('USen', 'CNzh'):
    for p in sorted(glob.glob(G + lang + '/*.msbt.zst')):
        fn = os.path.basename(p); M, _ = msbtx.load(p)
        if not getattr(M, 'atr_recs', None) or len(M.atr_pos) < 4: continue
        VM = msbtx.load(V + lang + '/' + fn)[0] if os.path.exists(V + lang + '/' + fn) else None
        hit = []
        for lab, i in M.labels.items():
            if fget(M, i, 3) != OLD or lab in NEVER.get(fn, ()): continue
            if lab not in FORCE.get(fn, ()) and VM and lab in VM.labels and VM.atr_recs and fget(VM, VM.labels[lab], 3) == OLD: continue
            hit.append((lab, i))
        if not hit: continue
        b = BK + lang + '_' + fn
        if not os.path.exists(b): shutil.copy(p, b)
        before = state(M); es, cnt, npos = M.atr_es, len(M.atr_recs), len(M.atr_pos)
        for lab, i in hit: fset(M, i, 3, NEW)
        open(p, 'wb').write(C.compress(M.encode()))
        M2, _ = msbtx.load(p); after = state(M2); hl = {l for l, _ in hit}
        assert (M2.atr_es, len(M2.atr_recs), len(M2.atr_pos)) == (es, cnt, npos)
        assert set(after) == set(before)
        for l in before:
            bt, ba = before[l]; at, aa = after[l]
            assert at == bt, l
            if l in hl: assert aa == ba[:3] + (NEW,) + ba[4:], l
            else: assert aa == ba, l
        tot += len(hit); print(lang, fn, len(hit), sorted(hl) if fn in FORCE else '')
print('entries changed', tot)
