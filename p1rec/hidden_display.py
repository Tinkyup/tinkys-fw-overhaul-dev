"""Owner 2026-12-02: every unit's hidden abilities shown under the personal on the stats page (rows L_Person01/02).
Skill.bin: one display row per entry of hidden_display_data.H, SID_[e]FW_disp_<key>, a clone of the inert
SID_エフェクト_操り (種類 0, no timing, no effect) with its own name / help / icon, and 配置確率 (+0x27A, 0 on every
other skill) = 0xED as the marker the stats-page code (pslots.py FILL) looks for. Person.bin: the display rows are
appended to each unit's 強制スキル. Hidden rows that carried another skill's name label (King's Majesty / Flawless Plan)
get the display row's name and help. Text EN + CN in Skill.msbt. Idempotent. Run skill_tiers_fix.py afterwards."""
import sys, struct, textwrap, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/p1rec')
from sk import SK
import msbtx
exec(open('/home/claude/p1rec/hidden_display_data.py').read())
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin'); P = SK(G + 'Person.bin')
MARK = 0xED; SRC = 'SID_エフェクト_操り'
assert S.F[130][0] == '配置確率' and S.F[130][3] == 0x27A and S.F[154][0] == '表示アイコン'
icons = set(S.get(k, 154) for k in S.rows if S.get(k, 154))
def clr(k, j):
    a = S.o(k) + S.F[j][3]; S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
T = {}
for pid, key, ne, nc, he, hc, ic in H:
    sid = 'SID_[e]FW_disp_' + key; ln, lh = 'MSID_FW_Disp_' + key, 'MSID_H_FW_Disp_' + key
    if sid not in S.rows: S.clone(SRC, sid)
    S.sptr(sid, 0, ln); S.sptr(sid, 2, lh); clr(sid, 1); S.strs(sid, 3, [])
    assert ic in icons, ic; S.sptr(sid, 154, ic); S.num(sid, 130, MARK)
    he = '\n'.join(textwrap.wrap(he.replace('\n', ' '), 55))
    for t, mx in ((he, 55), (hc, 24)):
        ls = t.split('\n'); assert len(ls) <= 3 and all(len(x) <= mx for x in ls), (key, ls)
    T[ln] = (ne, nc); T[lh] = (he, hc)
others = [k for k in S.rows if S.get(k, 130) == MARK and not k.startswith('SID_[e]FW_disp_')]
assert not others, others
# hidden rows that showed another skill's name
RENAME = {'SID_[e]FW_Churness_cull': 'Churness', 'SID_[e]FW_Chiara_firstblood': 'Chiara', 'SID_[e]FW_Baozi_slippery': 'Baozi_slippery',
          'SID_[e]FW_Baozi_with_Shenlo': 'Baozi', 'SID_[e]FW_Lechner_with_Gilchris': 'Lechner',
          'SID_[e]FW_Lechner_bloodscent': 'Lechner_bloodscent', 'SID_[e]FW_Dyan_turncoat': 'Dyan'}
for k, key in RENAME.items():
    S.sptr(k, 0, 'MSID_FW_Disp_' + key); S.sptr(k, 2, 'MSID_H_FW_Disp_' + key); S.strs(k, 3, [])
S.save(G + 'Skill.bin')
# Person forced lists
for pid in dict.fromkeys(h[0] for h in H):
    f = [s for s in (P.get(pid, 13) or []) if not s.startswith('SID_[e]FW_disp_')]
    P.strs(pid, 13, f + ['SID_[e]FW_disp_' + h[1] for h in H if h[0] == pid])
P.save(G + 'Person.bin')
# text
C = zstandard.ZstdCompressor(level=19)
for lang, li in (('USen', 0), ('CNzh', 1)):
    p = R + f'Msg/{lang}/Skill.msbt.zst'; M, _ = msbtx.load(p); n0 = len(M.labels)
    for lab, t in T.items():
        b = (t[li] + '\0').encode()
        if lab in M.labels: M.texts[M.labels[lab]] = b
        else: M.add(lab, b, 'MSID_H_FW_UCls_Lon' if '_H_' in lab else 'MSID_FW_UCls_Lon')
    open(p, 'wb').write(C.compress(M.encode())); print(lang, 'labels added', len(M.labels) - n0)
print('display rows', len(H), 'units', len(set(h[0] for h in H)))
