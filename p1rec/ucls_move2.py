"""Class abilities follow the new classes: Long's Iron Palm -> The Godhand, Yanjin's Silent Liturgy -> The Avatar.
New class marker SID_[e]FW_job_ザ・ゴッドハンド (copy of the War Monk marker) in the Godhand's 所持スキル; the four ability
rows require the new markers; help text names the new class (USen + CNzh)."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin'); J = SK(G + 'Job.bin')
NEW = 'SID_[e]FW_job_ザ・ゴッドハンド'
if NEW not in S.rows: S.clone('SID_[e]FW_job_バトルモンク', NEW)
MOVE = {'SID_FW_ucls_ロン': ('SID_[e]FW_job_バトルモンク', NEW), 'SID_[e]FW_ucls_ロン': ('SID_[e]FW_job_バトルモンク', NEW),
        'SID_FW_ucls_ガンシン': ('SID_[e]FW_job_ドルイド', 'SID_[e]FW_job_ジ・アヴァタール'), 'SID_[e]FW_ucls_ガンシン': ('SID_[e]FW_job_ドルイド', 'SID_[e]FW_job_ジ・アヴァタール')}
for k, (a, b) in MOVE.items():
    cur = S.get(k, 30); new = [[b if x == a else x for x in g] for g in cur]
    assert new != cur or all(b in g for g in cur), (k, cur); S.nested(k, 30, new)
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
own = J.get('JID_ザ・ゴッドハンド', 14)
if NEW not in own: J.strs('JID_ザ・ゴッドハンド', 14, own + [NEW])
J.save(G + 'Job.bin'); J = SK(G + 'Job.bin')
for k in MOVE: print(k, S.get(k, 30))
print('Godhand', J.get('JID_ザ・ゴッドハンド', 14), [S.get(NEW, i) for i in (0, 8, 140)], [S.get('SID_[e]FW_job_バトルモンク', i) for i in (0, 8, 140)])
C = zstandard.ZstdCompressor(level=19)
TX = {'USen': {'MSID_H_FW_UCls_Lon': ('[War Monk]', '[The Godhand]'), 'MSID_H_FW_UCls_Gan': ('[Druid]', '[The Avatar]')},
      'CNzh': {'MSID_H_FW_UCls_Lon': ('【武僧】', '【破拳神将】'), 'MSID_H_FW_UCls_Gan': ('【德鲁伊】', '【圣转神将】')}}
for lang, d in TX.items():
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, (a, b) in d.items():
        t = M.texts[M.labels[l]].split(b'\0')[0].decode()
        if b not in t: assert a in t, (l, t); t = t.replace(a, b)
        M.texts[M.labels[l]] = (t + '\x00').encode(); print(lang, l, repr(t), [len(x) for x in t.split('\n')])
    open(p, 'wb').write(C.compress(M.encode()))
