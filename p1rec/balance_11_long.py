"""Balance 11 (owner's design, 2026-11-30): Long's Qi Gong = first strike always physical, second strike always magical,
Mag % triggers a guaranteed second strike (follow-up).
- SID_FW_気功 (shown): timing 17 -> 4 (combat start, as the game's Requiem Style), roll Mag % kept (1016 < 1002),
  grants only SID_強制追撃効果. 行動 1 (when attacking) kept.
- New SID_[e]FW_気功[魔] (clone): timing 17 (per strike, as the game's Pursuit Defense), 行動 1, own strike count
  1027 >= 2 (the game's 'when making a follow-up' condition, No Mercy / Pursuit Defense), no roll, grants
  SID_魔法攻撃効果 + SID_魔法防御効果; needs gauntlets (SID_格闘); hidden (種類 0, 表示 4). In PID_ロン 強制スキル.
- Help text EN / CN. skill_tiers_fix.py re-run afterwards (pad row last). Backups bak_balance/*.p11."""
import sys, os, shutil, subprocess, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_balance/'
for f in ('GameData/Skill.bin', 'GameData/Person.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_') + '.p11'
    if not os.path.exists(b): shutil.copy(R + f, b)
    shutil.copy(b, R + f)
S = SK(G + 'Skill.bin'); Q = 'SID_FW_気功'; N = 'SID_[e]FW_気功[魔]'
assert S.get(Q, 19) == 17 and [S.get(Q, j) for j in (21, 23, 24, 25)] == [1, 1016, 5, 1002]
assert S.get(Q, 120) == ['SID_魔法攻撃効果', 'SID_魔法防御効果', 'SID_強制追撃効果']
S.clone(Q, N)
S.num(N, 8, 0); S.num(N, 140, 4); S.num(N, 23, 1027); S.num(N, 24, 4); S.num(N, 25, 2)
S.strs(N, 120, ['SID_魔法攻撃効果', 'SID_魔法防御効果'])
S.num(Q, 19, 4); S.strs(Q, 120, ['SID_強制追撃効果'])
S.save(G + 'Skill.bin')
P = SK(G + 'Person.bin'); cur = P.get('PID_ロン', 13)
if N not in cur: P.strs('PID_ロン', 13, cur + [N]); P.save(G + 'Person.bin')
print(subprocess.run([sys.executable, '/home/claude/p1rec/skill_tiers_fix.py', G], capture_output=True, text=True).stdout[-400:])
S = SK(G + 'Skill.bin'); fn = [f[0] for f in S.F]
for k in (Q, N): print(k, [(fn[j], S.get(k, j)) for j in (8, 19, 21, 22, 23, 24, 25, 27, 30, 31, 120, 140)])
print('Long forced', SK(G + 'Person.bin').get('PID_ロン', 13))
TX = ("When attacking with gauntlets, the first strike is\nphysical and the follow-up is magical. Unit makes a\nfollow-up regardless of AS. Trigger % = Mag.",
      '装备拳套攻击时，第一击为物理攻击，\n追击视为魔法攻击。\n根据魔力%几率无视攻速进行追击。')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    assert max(len(x) for x in TX[li].split('\n')) <= (55, 24)[li]
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels[S.get(Q, 2)]
    old = M.texts[i]; M.texts[i] = TX[li].encode() + old[old.index(b'\0'):]
    open(p, 'wb').write(C.compress(M.encode())); print(lang, repr(msbtx.load(p)[0].texts[i].decode()))
