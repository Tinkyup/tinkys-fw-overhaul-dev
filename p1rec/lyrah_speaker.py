"""Owner 2026-12-02: Lyrah's own lines showed Raksha's name and portrait. Speaker field 3 'ライラー' resolves to
PID_ライラー (the story's Raksha; Profile PRF_ライラー switches to MPID_Laksa / Raksha's look by AID_ラクシャ). Every
speaker value in the game's messages is a Person key without 'PID_'. This sets field 3 to 'FW_ライラー' (PID_FW_ライラー:
MPID_Lyra, PRF_FW_ライラー without condition, AID_FW_ライラー) on every message entry that is not the game's own entry
with that speaker. Game entries (Die.msbt: MID_EV_DIE_SC00_14_Lyr_001, MID_RETREAT_Lyr0_01, MID_DIE_Lyr0_01) untouched.
Backups p1rec/bak_lyrspk/<lang>_<file>. Idempotent. Run after hub29.py / build_sl_msgs.py / sl_text.py."""
import sys, glob, os, struct, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'; BK = '/home/claude/p1rec/bak_lyrspk/'
C = zstandard.ZstdCompressor(level=19); OLD, NEW = 'ライラー', 'FW_ライラー'
def fget(M, i, n):
    o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; t = bytes(M.atr_tail)
    return t[o:t.find(b'\0', o)].decode('utf8', 'replace') if 0 <= o < len(t) else ''
def fset(M, i, n, val):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
tot = 0
for lang in ('USen', 'CNzh'):
    for p in sorted(glob.glob(G + lang + '/*.msbt.zst')):
        fn = os.path.basename(p); M, _ = msbtx.load(p)
        if not getattr(M, 'atr_recs', None) or len(M.atr_pos) < 4: continue
        VM = msbtx.load(V + lang + '/' + fn)[0] if os.path.exists(V + lang + '/' + fn) else None
        hit = []
        for lab, i in M.labels.items():
            if fget(M, i, 3) != OLD: continue
            if VM and lab in VM.labels and VM.atr_recs and fget(VM, VM.labels[lab], 3) == OLD: continue
            hit.append((lab, i))
        if not hit: continue
        b = BK + lang + '_' + fn
        if not os.path.exists(b): shutil.copy(p, b)
        texts = {l: bytes(M.texts[i]) for l, i in M.labels.items()}
        for lab, i in hit: fset(M, i, 3, NEW)
        open(p, 'wb').write(C.compress(M.encode()))
        M2, _ = msbtx.load(p)
        assert {l: bytes(M2.texts[i]) for l, i in M2.labels.items()} == texts
        assert all(fget(M2, M2.labels[l], 3) == NEW for l, _ in hit)
        tot += len(hit); print(lang, fn, len(hit))
print('entries changed', tot)
