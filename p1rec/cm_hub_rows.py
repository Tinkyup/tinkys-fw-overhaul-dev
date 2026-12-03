"""Hub_000.bin: Cleobulus and Myson had no hub row at all (the game ships none for them), so they never stood in Dagsion
and had no monthly talk. Adds one free-time row each, like every other recruit: Mondays, two spots nobody uses that day."""
import sys
exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0])
rs, sl = CH
for pid, lbl, tmpl, day in (('PID_クレオブロス', 'クレオブロス_FW', 'ロン_FW', '月'), ('PID_ミュソン', 'ミュソン_FW', 'タホウニア_FW', '月')):
    if find_rows('キャラ_A1_1部', rs, pid): print('already', lbl); continue
    a = find_rows('キャラ_A1_1部', rs, tmpl)[0]
    n = append_row('キャラ_A1_1部', rs, a)
    F.ptr.pop(n + 32, None); F.set_ptr(n + 32, ('s', pid)); F.ptr.pop(n + 40, None); F.set_ptr(n + 40, ('s', lbl))
    set_scripts(n, sl, [('曜日指定', [day]), ('!キャラ配置済', [pid[4:]]), ('自由行動', []), ('月会話', [])])
    print('hub row', lbl)
open(P, 'wb').write(F.encode())
