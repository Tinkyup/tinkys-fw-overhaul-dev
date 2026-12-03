"""Balance proposal 6 (approved 2026-11-30): Fortuna.
- Person PID_フォトナ growths 60 -> 55 in every stat (495).
- Fortune's Dance all-stats buff +10 / +15 / +20 -> +4 / +6 / +8 (effect rows [効果] / 個人改 / 個人極, HP..Cha);
  heals 10 / 20 / 30, the haste row (Mov +1, AS / Avo +5) unchanged.
- Time Slip: both triggers Spd % -> Spd / 2 % (引数１ 1016 -> 1017 on SID_FW_ucls_フォトナ and SID_[e]FW_ucls_フォトナ).
- Help text EN / CN for the three dance ranks and Time Slip (shared label). Backups: bak_balance/*.p06."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_balance/'
for f in ('GameData/Skill.bin', 'GameData/Person.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_') + '.p06'
    if not os.path.exists(b): shutil.copy(R + f, b)
    shutil.copy(b, R + f)                       # re-runs start from the backup
P = SK(G + 'Person.bin'); p = 'PID_フォトナ'
assert [P.get(p, i) for i in range(87, 96)] == [60] * 9
for i in range(87, 96): P.num(p, i, 55)
P.save(G + 'Person.bin')
S = SK(G + 'Skill.bin')
EFF = {'SID_[e]特別な踊り（個人）[効果]': (10, 4), 'SID_[e]特別な踊り（個人改）[効果]': (15, 6), 'SID_[e]特別な踊り（個人極）[効果]': (20, 8)}
for k, (a, b) in EFF.items():
    assert [S.get(k, j) for j in range(75, 84)] == [a] * 9, k
    for j in range(75, 84): S.num(k, j, b)
TS = ('SID_FW_ucls_フォトナ', 'SID_[e]FW_ucls_フォトナ')
for k in TS:
    assert [S.get(k, j) for j in (23, 24, 25)] == [1016, 5, 1004], k
    S.num(k, 23, 1017)
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
print('growth', [SK(G + 'Person.bin').get(p, i) for i in range(87, 96)])
print('dance', {k: [S.get(k, j) for j in range(75, 84)] for k in EFF}, 'time slip', [S.get(k, 23) for k in TS])
assert S.get(TS[0], 2) == S.get(TS[1], 2)
TX = {S.get('SID_特別な踊り（個人）', 2): ('When using Dance, grants all stats +4 to\ntarget ally for the current phase and\nrestores 10 HP.',
                                          '对我方使用“跳舞”时，该名我方\n所有能力+4（仅限该行动阶段），\n并回复10HP。'),
      S.get('SID_特別な踊り（個人）＋', 2): ('When using Dance, grants all stats +6 to\ntarget ally for the current phase and\nrestores 20 HP.',
                                           '对我方使用“跳舞”时，该名我方\n所有能力+6（仅限该行动阶段），\n并回复20HP。'),
      S.get('SID_特別な踊り（個人）＋＋', 2): ('When using Dance, grants all stats +8 to\ntarget ally for the current phase and\nrestores 30 HP.',
                                            '对我方使用“跳舞”时，该名我方\n所有能力+8（仅限该行动阶段），\n并回复30HP。'),
      S.get(TS[0], 2): ("[The Apsara] In enemy's phase, unit attacks first.\nTrigger % = Spd ÷ 2. If unit attacks first, follow-up\noccurs before foe's counter. Trigger % = Spd ÷ 2.",
                        '【神乐神将】在敌方行动阶段中，\n根据（速度÷2）%几率先攻。若为先攻，\n根据（速度÷2）%几率在敌人反击前追击。')}
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    pth = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(pth)
    for l, tx in TX.items():
        assert max(len(x) for x in tx[li].split('\n')) <= (55 if li == 0 else 24) and tx[li].count('\n') <= 2, tx[li]
        i = M.labels[l]; old = M.texts[i]; z = old.index(b'\0'); M.texts[i] = tx[li].encode() + old[z:]
    open(pth, 'wb').write(C.compress(M.encode())); M, _ = msbtx.load(pth)
    for l in TX: print(lang, repr(M.texts[M.labels[l]].split(b'\0')[0].decode()))
