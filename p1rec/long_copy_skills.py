"""Owner 2026-12-01 ("it should give rival copy qi gong no? why does he have qi mastery?"): the rival merge keeps the enemy's
own person, so its forced skills stay; Long's copies still had the base game's personal skill SID_気の熟知 while the mod's
Long (PID_ロン) has SID_FW_気功 (+ SID_[e]FW_気功[魔]) and his unique-class pair SID_FW_ucls_ロン / SID_[e]FW_ucls_ロン (they
need SID_[e]FW_job_ザ・ゴッドハンド, i.e. only act in his unique class, which a rival copy takes from the record).
Person.bin 強制スキル of PID_SC12_03_ロン, PID_SC13_10_ロン, PID_DN_ロン: SID_気の熟知 replaced by those four (order kept,
other skills untouched); 除外スキル (empty on the copies) gets SID_[e]FW_zz_exclpad like PID_ロン, which the reclass code
needs to take the unique-class pair off (check_class_abilities.py). Backup p1rec/Person.before_longcopy.bin."""
import sys, os, shutil, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'; B = '/home/claude/p1rec/Person.before_longcopy.bin'
if not os.path.exists(B): shutil.copy(G, B)
COPIES = ['PID_SC12_03_ロン', 'PID_SC13_10_ロン', 'PID_DN_ロン']
NEW = ['SID_FW_気功', 'SID_[e]FW_気功[魔]', 'SID_FW_ucls_ロン', 'SID_[e]FW_ucls_ロン']
P = SK(G); K = P.K; rs = P.t['rs']; b0 = P.i['rows']; F = P.F[13]
rows = {key(K, b0 + rs * r): r for r in range(P.i['count'])}
before = {k: [cell(K, b0 + rs * r, f) for f in P.F] for k, r in rows.items() if k}
for k in COPIES:
    cur = cell(K, b0 + rs * rows[k], F)
    if 'SID_気の熟知' not in cur: print(k, 'already', cur); continue
    i = cur.index('SID_気の熟知'); lst = cur[:i] + NEW + cur[i + 1:]
    a = b0 + rs * rows[k] + F[3]; arr = K.append(bytes(8 * len(lst)))
    for q, t in enumerate(lst): K.set_ptr(arr + 8 * q, ('s', t))
    struct.pack_into('<HH', K.data, a, len(lst), 8); K.set_ptr(a + 8, ('d', arr))
FX = P.F[14]
for k in COPIES:
    cur = cell(K, b0 + rs * rows[k], FX) or []
    if 'SID_[e]FW_zz_exclpad' in cur: continue
    lst = cur + ['SID_[e]FW_zz_exclpad']
    a = b0 + rs * rows[k] + FX[3]; arr = K.append(bytes(8 * len(lst)))
    for q, t in enumerate(lst): K.set_ptr(arr + 8 * q, ('s', t))
    struct.pack_into('<HH', K.data, a, len(lst), 8); K.set_ptr(a + 8, ('d', arr))
open(G, 'wb').write(K.encode())
Q = SK(G); K2 = Q.K
for k, r in rows.items():
    if not k: continue
    now = [cell(K2, Q.i['rows'] + rs * r, f) for f in Q.F]
    if k in COPIES: assert now[:13] == before[k][:13] and now[15:] == before[k][15:]; print(k, now[13], now[14])
    else: assert now == before[k], k
