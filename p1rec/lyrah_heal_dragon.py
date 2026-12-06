"""Owner 2026-12-06: "when lyrah hp drops to 1, the healing triggered in the same enemy round making her never able to
transform - the healing should only trigger AFTER she transforms".
Cause (data read, transform code read in beckon_code.py part 4): a fatal blow leaves her at 1 HP (SID_[e]FW_Lyrah_竜化守り,
closecall_anyhp_code.py); she transforms only if HP == 1 at the next phase start / end hook (0x729240 / 0x7296DC). Her
personal ability Beckoner's Embrace, SID_FW_ucls_ライラー (clone of SID_破戒僧: effect 10, 100% of max HP, after combat,
side 0 = also in the Enemy Phase), heals her to full after a counter-kill, before that check.
Fix: its 必要スキル (field 30, all needed) [[SID_[e]FW_job_ジ・アヴァタール, SID_撃破済み]] -> [[SID_ナバテア竜, SID_撃破済み]].
SID_ナバテア竜 is a class skill of her dragon class JID_FW_ライラー竜 (and the other dragon classes; only Lyrah has this
ability). Partly traced (research 2026-12-06): while transformed, the skill set is built from the morph class (+0x198,
0x6C6CC0), so the Avatar marker is absent then and the dragon class's skills present. The Def/Res Shift half
(SID_[e]FW_ucls_ライラー, Avatar only) is unchanged. Help text EN / CN reworded.
Skill.bin is edited in place on the current file (backup bak_lyrheal/ before the first run); idempotent. Run again after
any script that rebuilds Skill.bin from an older backup (class_paths.py, prestige_*.py; iconjob/rd/install.py edits in place)."""
import sys, os, shutil, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/work72']
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_lyrheal/'
os.makedirs(BK, exist_ok=True)
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_')
    if not os.path.exists(b): shutil.copy(R + f, b)
K, F = 'SID_FW_ucls_ライラー', 30
NEW = [['SID_ナバテア竜', 'SID_撃破済み']]
S = SK(G + 'Skill.bin'); assert S.F[F][0] == '必要スキル'
assert S.get(K, F) in ([['SID_[e]FW_job_ジ・アヴァタール', 'SID_撃破済み']], NEW), S.get(K, F)
J = SK(G + 'Job.bin'); assert 'SID_ナバテア竜' in J.get('JID_FW_ライラー竜', 14)
assert [k for k in SK(G + 'Person.bin').rows if K in repr(SK(G + 'Person.bin').get(k, [j for j, f in enumerate(SK(G + 'Person.bin').F) if f[0] == '強制スキル'][0]))]
if S.get(K, F) != NEW: S.nested(K, F, NEW); S.save(G + 'Skill.bin')
S = SK(G + 'Skill.bin'); B = SK(BK + 'GameData_Skill.bin'); assert list(S.rows) == list(B.rows)
for k in B.rows:
    for j in range(len(B.F)):
        if (k, j) == (K, F): assert S.get(k, j) == NEW; continue
        assert S.get(k, j) == B.get(k, j), (k, B.F[j][0])
H = S.get(K, 2)
TX = ("[The Avatar] If unit's magical attack hits, inflicts\nDef/Res Shift. Dragon form: after defeating a foe,\n"
      "recovers HP equal to max HP. Trigger % = Cha ÷ 2.",
      '【圣转神将】魔法命中时使敌人陷入防转状态。\n龙形态时击破敌人后HP全回复。\n均根据（魅力÷2）%几率发动。')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    tx = TX[li]; lines = tx.split('\n'); assert len(lines) <= 3 and max(map(len, lines)) <= (55 if li == 0 else 24), tx
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    i = M.labels[H]; old = M.texts[i]; z = old.index(b'\0'); M.texts[i] = tx.encode() + old[z:]
    open(p, 'wb').write(C.compress(M.encode())); M, _ = msbtx.load(p)
    M0, _ = msbtx.load(BK + 'Msg_%s_Skill.msbt.zst' % lang)
    assert set(M.labels) == set(M0.labels) and all(M.texts[M.labels[l]] == M0.texts[M0.labels[l]] for l in M.labels if l != H)
    print(lang, repr(M.texts[i].split(b'\0')[0].decode()))
print(K, '必要スキル', S.get(K, F))
