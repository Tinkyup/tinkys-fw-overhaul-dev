"""Owner 2026-11-30: the units the mod adds to Dagsion's free roam (the rows gated by a recruit switch,
!フラグチェック 因果報酬_状態_<suffix>) stood there from 1449/1/31 (同期_日付_スカウト可能_メインPC), i.e. from early February.
They now also need フラグチェック 進行_開始_ダグシオン大剣闘祭_開催: Variable.bin date flag, ON from 1449/3/1 11:59 (the opening
of the Grand Festival), same kind of date variable (更新 3, 変化 2) as the scout date. Only Hub_000 キャラ_A1_1部.
Hub condition evaluator 0x12FED00: type 1 (フラグチェック) fails when the variable is missing or 0.
Idempotent; backup Hub_000.before_festgate.bin."""
import shutil, os
src = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0]; ns = {}; exec(src, ns)
P = ns['P']; bak = '/home/claude/p1rec/Hub_000.before_festgate.bin'
if not os.path.exists(bak): shutil.copy(P, bak)
GATE = ('フラグチェック', ['進行_開始_ダグシオン大剣闘祭_開催'])
F = ns['F']; rs, sl = ns['CH']; lo, cnt, b = ns['grp']('キャラ_A1_1部'); done = []; skipped = []
for k in range(cnt):
    o = b + rs * k; pid = ns['s'](o + 32); lab = ns['s'](o + 40); sc = ns['get_scripts'](o, sl)
    if not any(n == '!フラグチェック' and a and a[0].startswith('因果報酬_状態_') for n, a in sc): continue
    if any(n == GATE[0] and a == GATE[1] for n, a in sc): done.append((lab, 'already')); continue
    if len(sc) >= len(sl): skipped.append(lab); continue
    i = [j for j, (n, a) in enumerate(sc) if n == '!フラグチェック'][0]
    ns['set_scripts'](o, sl, sc[:i + 1] + [GATE] + sc[i + 1:]); done.append((lab, len(sc) + 1))
open(P, 'wb').write(F.encode())
print('gated', len(done), done, 'no free slot', skipped)
